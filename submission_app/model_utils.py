"""
PhytoVision (Submission Build) — Model loading and prediction utilities.
Uses Stage 8H (stage8h_best_model.keras) as the primary model with automatic
try/except fallback to phytovision_17species_final.keras.
Preprocessing matches training (224x224 RGB float32 in [0, 255];
the saved Keras model includes its own Rescaling(1/127.5, offset=-1) layer).
"""
from __future__ import annotations

import json
import math
import os
import tempfile
from pathlib import Path
from typing import Optional

import numpy as np
import streamlit as st
from PIL import Image, ImageOps

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("KERAS_HOME", str(Path(tempfile.gettempdir()) / "phytovision_keras"))

_APP_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT = _APP_DIR.parent

STAGE8H_MODEL_PATH = (
    _APP_DIR / "models" / "stage8h_best_model.keras"
    if (_APP_DIR / "models" / "stage8h_best_model.keras").is_file()
    else _PROJECT_ROOT / "experiments" / "stage8h" / "best_model.keras"
)
FALLBACK_MODEL_PATH = (
    _APP_DIR / "models" / "phytovision_17species_final.keras"
    if (_APP_DIR / "models" / "phytovision_17species_final.keras").is_file()
    else _PROJECT_ROOT / "models" / "phytovision_17species_final.keras"
)
CLASS_PATH = (
    _APP_DIR / "models" / "class_names_17.txt"
    if (_APP_DIR / "models" / "class_names_17.txt").is_file()
    else _PROJECT_ROOT / "models" / "class_names_17.txt"
)
PLANTS_JSON = _APP_DIR / "plants.json"

_N_CLASSES = 17
_MAX_ENTROPY = math.log2(_N_CLASSES)
_ACTIVE_RUNTIME_INFO: dict[str, object] = {}

_PLANT_NAME_ALIASES = {
    "chikku": "Chikku (Sapodilla)",
    "dragon_fruit": "Dragon Fruit",
    "dragon fruit": "Dragon Fruit",
}


def format_species_name(label: str) -> str:
    return label.replace("_", " ").strip()


def get_active_model_info() -> dict:
    if _ACTIVE_RUNTIME_INFO:
        return dict(_ACTIVE_RUNTIME_INFO)
    if STAGE8H_MODEL_PATH.is_file():
        return {"name": "Stage 8H Candidate (MobileNetV2)", "path": str(STAGE8H_MODEL_PATH), "is_fallback": False}
    return {"name": "Original Production Fallback (MobileNetV2)", "path": str(FALLBACK_MODEL_PATH), "is_fallback": True}


@st.cache_resource(show_spinner=False)
def load_model():
    import tensorflow as tf

    if STAGE8H_MODEL_PATH.is_file():
        try:
            mdl = tf.keras.models.load_model(str(STAGE8H_MODEL_PATH))
            _ACTIVE_RUNTIME_INFO.update({"name": "Stage 8H Candidate (MobileNetV2)", "path": str(STAGE8H_MODEL_PATH), "is_fallback": False})
            return mdl
        except Exception:
            pass

    if FALLBACK_MODEL_PATH.is_file():
        mdl = tf.keras.models.load_model(str(FALLBACK_MODEL_PATH))
        _ACTIVE_RUNTIME_INFO.update({"name": "Original Production Fallback (MobileNetV2)", "path": str(FALLBACK_MODEL_PATH), "is_fallback": True})
        return mdl

    raise FileNotFoundError("Neither primary Stage 8H nor fallback model checkpoint could be loaded.")


@st.cache_data(show_spinner=False)
def load_class_names() -> list[str]:
    if not CLASS_PATH.is_file():
        raise FileNotFoundError(f"Class names file not found: {CLASS_PATH}")
    names = [n.strip() for n in CLASS_PATH.read_text(encoding="utf-8").splitlines() if n.strip()]
    if len(names) != _N_CLASSES:
        raise ValueError(f"Expected {_N_CLASSES} class names, got {len(names)}.")
    return names


@st.cache_data(show_spinner=False)
def load_plants_json() -> list[dict]:
    if not PLANTS_JSON.is_file():
        raise FileNotFoundError(f"Plant data file not found: {PLANTS_JSON}")
    with open(PLANTS_JSON, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    if isinstance(data, dict) and "plants" in data:
        return data["plants"]
    if isinstance(data, list):
        return data
    raise ValueError("Unexpected structure in plants.json.")


@st.cache_data(show_spinner=False)
def load_plants_metadata() -> dict:
    if not PLANTS_JSON.is_file():
        return {}
    with open(PLANTS_JSON, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    return data.get("metadata", {}) if isinstance(data, dict) else {}


def preprocess_image(image: Image.Image) -> np.ndarray:
    img = ImageOps.exif_transpose(image)
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        img = Image.alpha_composite(bg, rgba).convert("RGB")
    else:
        img = img.convert("RGB")
    img = img.resize((224, 224), Image.Resampling.BILINEAR)
    arr = np.array(img, dtype=np.float32)
    return np.expand_dims(arr, axis=0)


def _softmax_entropy_bits(probs: np.ndarray) -> float:
    p = np.clip(probs, 1e-9, 1.0)
    return float(-np.sum(p * np.log2(p)))


def assess_uncertainty(probs: np.ndarray) -> dict:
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


def predict(image: Image.Image) -> dict:
    model = load_model()
    class_names = load_class_names()
    arr = preprocess_image(image)
    preds = model.predict(arr, verbose=0)[0]

    if len(preds) != len(class_names):
        raise ValueError(f"Model output size ({len(preds)}) != class count ({len(class_names)}).")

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


def get_plant_info(plant_name: str) -> Optional[dict]:
    plants = load_plants_json()
    key = plant_name.strip().lower()
    target = _PLANT_NAME_ALIASES.get(key, format_species_name(plant_name)).lower()
    for record in plants:
        cname = record.get("common_name", "").strip().lower()
        if cname == target or cname == key:
            return record
    return None
