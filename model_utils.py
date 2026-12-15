"""
PhytoVision — Model loading and prediction utilities.
All preprocessing matches train_final.py (224x224 RGB float32 in [0, 255];
the saved Keras model includes its own Rescaling(1/127.5, offset=-1) layer).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Optional

import numpy as np
import streamlit as st
from PIL import Image

# ── Paths (always relative to this file's location) ────────────────────────
_ROOT = Path(__file__).resolve().parent
_PRIMARY_MODEL_REL = Path("models") / "phytovision_17species_final.keras"
_FALLBACK_MODEL_REL = Path("submission_app") / "models" / "stage8h_best_model.keras"
_PRIMARY_CLASS_REL = Path("models") / "class_names_17.txt"
_FALLBACK_CLASS_REL = Path("submission_app") / "models" / "class_names_17.txt"


def resolve_model_path(root: Optional[Path] = None) -> Path:
    """Resolve the trained model path, preferring root models/ and falling back to Stage 8H."""
    base = Path(root) if root is not None else _ROOT
    primary = base / _PRIMARY_MODEL_REL
    if primary.is_file():
        return primary
    fallback = base / _FALLBACK_MODEL_REL
    if fallback.is_file():
        return fallback
    return primary


def resolve_class_path(root: Optional[Path] = None) -> Path:
    """Resolve class_names_17.txt, preferring root models/ and falling back to submission_app/models/."""
    base = Path(root) if root is not None else _ROOT
    primary = base / _PRIMARY_CLASS_REL
    if primary.is_file():
        return primary
    fallback = base / _FALLBACK_CLASS_REL
    if fallback.is_file():
        return fallback
    return primary


def _display_rel_path(target: Path, base: Path) -> str:
    """Return a forward-slash path relative to base when possible."""
    try:
        return target.resolve().relative_to(base.resolve()).as_posix()
    except ValueError:
        return target.as_posix()


def get_active_model_metadata(root: Optional[Path] = None) -> dict:
    """Return metadata describing the active model checkpoint and class-names path."""
    base = Path(root) if root is not None else _ROOT
    if root is not None:
        model_target = resolve_model_path(base)
        class_target = resolve_class_path(base)
    else:
        model_target = MODEL_PATH if MODEL_PATH.is_file() else resolve_model_path(_ROOT)
        class_target = CLASS_PATH if CLASS_PATH.is_file() else resolve_class_path(_ROOT)

    available = model_target.is_file()
    model_filename = model_target.name
    is_original_root = available and model_filename == _PRIMARY_MODEL_REL.name
    is_stage8h_fallback = available and model_filename == _FALLBACK_MODEL_REL.name

    return {
        "available": available,
        "model_filename": model_filename,
        "model_path": _display_rel_path(model_target, base),
        "class_path": _display_rel_path(class_target, base),
        "is_original_root": is_original_root,
        "is_stage8h_fallback": is_stage8h_fallback,
    }


MODEL_PATH = resolve_model_path(_ROOT)
CLASS_PATH = resolve_class_path(_ROOT)
PLANTS_JSON = _ROOT / "plants.json"
ENRICHMENT_JSON = _ROOT / "data" / "species_enrichment.json"

# ── Model & uncertainty constants ──────────────────────────────────────────
_N_CLASSES = 17
_MAX_ENTROPY = math.log2(_N_CLASSES)  # ≈ 4.087 bits for 17 classes

# Alias mapping from class_names_17.txt labels to plants.json common_name
_PLANT_NAME_ALIASES = {
    "chikku": "Chikku (Sapodilla)",
    "dragon_fruit": "Dragon Fruit",
    "dragon fruit": "Dragon Fruit",
}


def format_species_name(label: str) -> str:
    """Format a class label for display (e.g. 'Dragon_Fruit' -> 'Dragon Fruit')."""
    return label.replace("_", " ").strip()


# ── Cached model & data loading ────────────────────────────────────────────
@st.cache_resource(show_spinner=False)
def load_model():
    """Load the trained 17-species MobileNetV2 model once and cache it."""
    target = MODEL_PATH if MODEL_PATH.is_file() else resolve_model_path(_ROOT)
    if not target.is_file():
        primary = _ROOT / _PRIMARY_MODEL_REL
        fallback = _ROOT / _FALLBACK_MODEL_REL
        raise FileNotFoundError(
            "Trained model not found. Checked:\n"
            f"  1. {primary}\n"
            f"  2. {fallback}\n"
            "Make sure either 'models/phytovision_17species_final.keras' or "
            "'submission_app/models/stage8h_best_model.keras' exists."
        )
    import tensorflow as tf  # deferred import keeps startup fast

    model = tf.keras.models.load_model(str(target))
    return model


@st.cache_data(show_spinner=False)
def load_class_names() -> list[str]:
    """Load the 17 classification labels from the resolved class_names_17.txt."""
    target = CLASS_PATH if CLASS_PATH.is_file() else resolve_class_path(_ROOT)
    if not target.is_file():
        primary = _ROOT / _PRIMARY_CLASS_REL
        fallback = _ROOT / _FALLBACK_CLASS_REL
        raise FileNotFoundError(
            "Class names file not found. Checked:\n"
            f"  1. {primary}\n"
            f"  2. {fallback}\n"
            "Make sure either 'models/class_names_17.txt' or "
            "'submission_app/models/class_names_17.txt' exists."
        )
    names = target.read_text(encoding="utf-8").splitlines()
    names = [n.strip() for n in names if n.strip()]
    if len(names) != _N_CLASSES:
        raise ValueError(
            f"Expected {_N_CLASSES} class names, got {len(names)}. "
            f"Check '{target}'."
        )
    return names


@st.cache_data(show_spinner=False)
def load_plants_json() -> list[dict]:
    """Load botanical records from plants.json."""
    if not PLANTS_JSON.is_file():
        raise FileNotFoundError(
            f"Plant data file not found: {PLANTS_JSON}\n"
            "Make sure 'plants.json' exists in the project root."
        )
    with open(PLANTS_JSON, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    if isinstance(data, dict) and "plants" in data:
        return data["plants"]
    if isinstance(data, list):
        return data
    raise ValueError("Unexpected structure in plants.json.")


@st.cache_data(show_spinner=False)
def load_plants_metadata() -> dict:
    """Load top-level metadata and disclaimer from plants.json."""
    if not PLANTS_JSON.is_file():
        return {}
    with open(PLANTS_JSON, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    if isinstance(data, dict):
        return data.get("metadata", {})
    return {}


# ── Image preprocessing (matches train_final.py exactly) ───────────────────
def preprocess_image(image: Image.Image) -> np.ndarray:
    """
    Preprocess a PIL image for phytovision_17species_final.keras inference.

    During training (train_final.py), tf.keras.utils.image_dataset_from_directory
    loaded images as 224x224 RGB float32 tensors in [0, 255], and the model's
    internal Rescaling(1/127.5, offset=-1) layer normalized them to [-1, 1].
    Therefore, we pass [0, 255] float32 values directly without calling
    mobilenet_v2.preprocess_input() externally.
    """
    img = image.convert("RGB").resize((224, 224))
    arr = np.array(img, dtype=np.float32)
    arr = np.expand_dims(arr, axis=0)
    return arr


# ── Uncertainty / reliability assessment ───────────────────────────────────
def _softmax_entropy_bits(probs: np.ndarray) -> float:
    """Compute Shannon entropy (in bits) of a softmax probability vector."""
    p = np.clip(probs, 1e-9, 1.0)
    return float(-np.sum(p * np.log2(p)))


def assess_uncertainty(probs: np.ndarray) -> dict:
    """
    Compute prediction spread metrics from the 17-class softmax output.

    Important limitation:
      Softmax probabilities and entropy only measure how concentrated the model's
      scores are across the 17 supported classes. An unsupported plant species or
      non-plant object can still receive a high softmax score and low entropy.
      Therefore, these indicators are advisory only and never prove correctness.
    """
    sorted_probs = np.sort(probs)[::-1]
    top1_prob = float(sorted_probs[0])
    top2_prob = float(sorted_probs[1]) if len(sorted_probs) > 1 else 0.0
    margin = top1_prob - top2_prob

    entropy = _softmax_entropy_bits(probs)
    entropy_fraction = entropy / _MAX_ENTROPY

    if top1_prob < 0.50 or margin < 0.15 or entropy_fraction > 0.60:
        level = "high"
        message = (
            "The model's scores are spread across multiple species (low top-class "
            "probability, narrow margin, or high entropy). This image may be ambiguous, "
            "poorly lit, or an unsupported species not among the 17 trained plants."
        )
    elif top1_prob < 0.75 or entropy_fraction > 0.35:
        level = "moderate"
        message = (
            "Moderate prediction uncertainty across the 17 supported species. "
            "Please verify visually against the botanical characteristics below "
            "and confirm the plant is one of the 17 supported species."
        )
    else:
        level = "low"
        message = (
            "The model assigned a concentrated softmax score to the top species. "
            "Note: High softmax probability is NOT proof that a prediction is correct "
            "or that the uploaded image belongs to one of the 17 supported species."
        )

    return {
        "entropy": entropy,
        "entropy_fraction": entropy_fraction,
        "top1_prob": top1_prob,
        "top2_prob": top2_prob,
        "margin": margin,
        "level": level,
        "message": message,
    }


# ── Prediction ──────────────────────────────────────────────────────────────
def predict(image: Image.Image) -> dict:
    """
    Run 17-species inference on a PIL image.

    Returns a dict with:
        top_class    – raw class label from class_names_17.txt (e.g. "Dragon_Fruit")
        plant        – formatted display name (e.g. "Dragon Fruit")
        confidence   – float [0..1] softmax score for top class
        top3         – list of (raw_label, score) for top 3 predictions
        probs        – full 17-class softmax probability array
        uncertainty  – uncertainty metrics dict from assess_uncertainty()
    """
    model = load_model()
    class_names = load_class_names()

    arr = preprocess_image(image)
    preds = model.predict(arr, verbose=0)[0]  # shape: (17,)

    if len(preds) != len(class_names):
        raise ValueError(
            f"Model output size ({len(preds)}) does not match class count ({len(class_names)})."
        )

    top_indices = np.argsort(preds)[::-1][:3]
    top_class = class_names[top_indices[0]]
    confidence = float(preds[top_indices[0]])
    plant = format_species_name(top_class)

    top3 = [(class_names[i], float(preds[i])) for i in top_indices]
    uncertainty = assess_uncertainty(preds)

    return {
        "top_class": top_class,
        "plant": plant,
        "confidence": confidence,
        "top3": top3,
        "probs": preds,
        "uncertainty": uncertainty,
    }


# ── Plant info lookup ───────────────────────────────────────────────────────
def get_plant_info(plant_name: str) -> Optional[dict]:
    """
    Return the plants.json record for a given class label or common name, or None.
    Handles aliases such as 'Chikku' -> 'Chikku (Sapodilla)' and 'Dragon_Fruit' -> 'Dragon Fruit'.
    """
    plants = load_plants_json()
    key = plant_name.strip().lower()
    target = _PLANT_NAME_ALIASES.get(key, format_species_name(plant_name)).lower()

    for record in plants:
        cname = record.get("common_name", "").strip().lower()
        if cname == target or cname == key:
            return record
    return None


@st.cache_data(show_spinner=False)
def load_species_enrichment() -> dict:
    """Load additive species enrichment (images, fruit varieties, reference links)."""
    if not ENRICHMENT_JSON.is_file():
        return {}
    with open(ENRICHMENT_JSON, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    return data.get("species", {}) if isinstance(data, dict) else {}


def get_species_enrichment(plant_name: str) -> dict:
    """Return enrichment dict for a given class label or common name, or {}."""
    species_map = load_species_enrichment()
    key = plant_name.strip().lower()
    target = _PLANT_NAME_ALIASES.get(key, format_species_name(plant_name)).lower()
    for name, entry in species_map.items():
        if name.strip().lower() in (target, key):
            return entry
    return {}
