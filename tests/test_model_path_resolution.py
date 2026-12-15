"""Tests for root model/class-names path resolution, fallbacks, and real inference."""

from __future__ import annotations

import hashlib
import os
import sys
import tempfile
from pathlib import Path

from PIL import Image
import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("KERAS_HOME", str(Path(tempfile.gettempdir()) / "phytovision_keras_test"))

import model_utils  # noqa: E402

EXPECTED_CLASSES_17 = [
    "Apple",
    "Banana",
    "Chikku",
    "Coconut",
    "Dragon_Fruit",
    "Grapes",
    "Guava",
    "Jackfruit",
    "Lemon",
    "Mango",
    "Neem",
    "Orange",
    "Papaya",
    "Pineapple",
    "Pomegranate",
    "Strawberry",
    "Watermelon",
]

ROOT_MODEL_SHA256 = "c7d2765f4ceff664b1d63988d389c46a5c39d78d6df0d7d912ae8289b15c35a9"
STAGE8H_MODEL_SHA256 = "5b28f5c368c868197295cb8027c7f5f3ee59c463b68cfbfecf64808dbd1510e6"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_root_model_and_class_preferred_when_both_exist(tmp_path: Path) -> None:
    """When root models/ files exist, they take precedence over submission_app/models/."""
    root_model = tmp_path / "models" / "phytovision_17species_final.keras"
    fallback_model = tmp_path / "submission_app" / "models" / "stage8h_best_model.keras"
    root_classes = tmp_path / "models" / "class_names_17.txt"
    fallback_classes = tmp_path / "submission_app" / "models" / "class_names_17.txt"

    for p in (root_model, fallback_model, root_classes, fallback_classes):
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("stub", encoding="utf-8")

    assert model_utils.resolve_model_path(tmp_path) == root_model
    assert model_utils.resolve_class_path(tmp_path) == root_classes


def test_stage8h_and_class_fallback_when_root_missing(tmp_path: Path) -> None:
    """When root models/ is absent (e.g. Streamlit Cloud), resolve to submission_app/models/."""
    fallback_model = tmp_path / "submission_app" / "models" / "stage8h_best_model.keras"
    fallback_classes = tmp_path / "submission_app" / "models" / "class_names_17.txt"
    fallback_model.parent.mkdir(parents=True, exist_ok=True)
    fallback_model.write_bytes(b"stub-model")
    fallback_classes.write_text("\n".join(EXPECTED_CLASSES_17), encoding="utf-8")

    assert model_utils.resolve_model_path(tmp_path) == fallback_model
    assert model_utils.resolve_class_path(tmp_path) == fallback_classes


def test_load_class_names_fallback_reads_all_17_classes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify load_class_names reads all 17 labels cleanly from the fallback directory."""
    fallback_classes = tmp_path / "submission_app" / "models" / "class_names_17.txt"
    fallback_classes.parent.mkdir(parents=True, exist_ok=True)
    fallback_classes.write_text("\n".join(EXPECTED_CLASSES_17), encoding="utf-8")

    monkeypatch.setattr(model_utils, "_ROOT", tmp_path)
    monkeypatch.setattr(model_utils, "CLASS_PATH", model_utils.resolve_class_path(tmp_path))
    model_utils.load_class_names.clear()
    try:
        names = model_utils.load_class_names()
        assert names == EXPECTED_CLASSES_17
        assert len(names) == 17
    finally:
        model_utils.load_class_names.clear()


def test_informative_error_when_neither_model_nor_classes_exist(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify FileNotFoundError lists both primary and fallback paths when missing."""
    monkeypatch.setattr(model_utils, "_ROOT", tmp_path)
    monkeypatch.setattr(model_utils, "MODEL_PATH", model_utils.resolve_model_path(tmp_path))
    monkeypatch.setattr(model_utils, "CLASS_PATH", model_utils.resolve_class_path(tmp_path))
    model_utils.load_model.clear()
    model_utils.load_class_names.clear()
    try:
        with pytest.raises(FileNotFoundError) as model_exc:
            model_utils.load_model()
        msg = str(model_exc.value)
        assert "phytovision_17species_final.keras" in msg
        assert "stage8h_best_model.keras" in msg

        with pytest.raises(FileNotFoundError) as cls_exc:
            model_utils.load_class_names()
        cls_msg = str(cls_exc.value)
        assert "models" in cls_msg
        assert "submission_app" in cls_msg
    finally:
        model_utils.load_model.clear()
        model_utils.load_class_names.clear()


def test_actual_root_and_fallback_prediction_and_hashes(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify real model loading, 17-class ordering, prediction output, and unchanged model SHA-256."""
    root_model_file = ROOT_DIR / "models" / "phytovision_17species_final.keras"
    stage8h_model_file = ROOT_DIR / "submission_app" / "models" / "stage8h_best_model.keras"
    sample_img_path = ROOT_DIR / "assets" / "species" / "mango.jpg"

    assert stage8h_model_file.is_file(), "Committed Stage 8H fallback model is missing."
    assert _sha256(stage8h_model_file) == STAGE8H_MODEL_SHA256
    if root_model_file.is_file():
        assert _sha256(root_model_file) == ROOT_MODEL_SHA256

    sample_img = Image.open(sample_img_path)

    # 1. Test default resolution on current machine
    model_utils.load_model.clear()
    model_utils.load_class_names.clear()
    names = model_utils.load_class_names()
    assert names == EXPECTED_CLASSES_17
    res_primary = model_utils.predict(sample_img)
    assert res_primary["top_class"] == "Mango"
    assert len(res_primary["probs"]) == 17
    assert abs(float(res_primary["probs"].sum()) - 1.0) < 1e-4

    # 2. Explicitly simulate Streamlit Cloud environment where root models/ is absent
    stage8h_classes = ROOT_DIR / "submission_app" / "models" / "class_names_17.txt"
    monkeypatch.setattr(model_utils, "MODEL_PATH", stage8h_model_file)
    monkeypatch.setattr(model_utils, "CLASS_PATH", stage8h_classes)
    model_utils.load_model.clear()
    model_utils.load_class_names.clear()
    try:
        cloud_names = model_utils.load_class_names()
        assert cloud_names == EXPECTED_CLASSES_17
        res_cloud = model_utils.predict(sample_img)
        assert res_cloud["top_class"] == "Mango"
        assert len(res_cloud["probs"]) == 17
        assert abs(float(res_cloud["probs"].sum()) - 1.0) < 1e-4
    finally:
        model_utils.load_model.clear()
        model_utils.load_class_names.clear()

    # Re-verify hashes after inference
    assert _sha256(stage8h_model_file) == STAGE8H_MODEL_SHA256
    if root_model_file.is_file():
        assert _sha256(root_model_file) == ROOT_MODEL_SHA256


def test_get_active_model_metadata_states(tmp_path: Path) -> None:
    """Verify metadata helper distinguishes root, Stage 8H fallback, and missing states."""
    # Neither exists
    missing_meta = model_utils.get_active_model_metadata(tmp_path)
    assert missing_meta["available"] is False
    assert missing_meta["is_original_root"] is False
    assert missing_meta["is_stage8h_fallback"] is False

    # Fallback only
    fb_model = tmp_path / "submission_app" / "models" / "stage8h_best_model.keras"
    fb_cls = tmp_path / "submission_app" / "models" / "class_names_17.txt"
    fb_model.parent.mkdir(parents=True, exist_ok=True)
    fb_model.write_bytes(b"stub-stage8h")
    fb_cls.write_text("\n".join(EXPECTED_CLASSES_17), encoding="utf-8")

    fb_meta = model_utils.get_active_model_metadata(tmp_path)
    assert fb_meta["available"] is True
    assert fb_meta["is_original_root"] is False
    assert fb_meta["is_stage8h_fallback"] is True
    assert fb_meta["model_filename"] == "stage8h_best_model.keras"
    assert fb_meta["model_path"] == "submission_app/models/stage8h_best_model.keras"
    assert fb_meta["class_path"] == "submission_app/models/class_names_17.txt"

    # Both root and fallback exist -> root wins
    rt_model = tmp_path / "models" / "phytovision_17species_final.keras"
    rt_cls = tmp_path / "models" / "class_names_17.txt"
    rt_model.parent.mkdir(parents=True, exist_ok=True)
    rt_model.write_bytes(b"stub-root")
    rt_cls.write_text("\n".join(EXPECTED_CLASSES_17), encoding="utf-8")

    rt_meta = model_utils.get_active_model_metadata(tmp_path)
    assert rt_meta["available"] is True
    assert rt_meta["is_original_root"] is True
    assert rt_meta["is_stage8h_fallback"] is False
    assert rt_meta["model_filename"] == "phytovision_17species_final.keras"
    assert rt_meta["model_path"] == "models/phytovision_17species_final.keras"
    assert rt_meta["class_path"] == "models/class_names_17.txt"


def test_about_page_displays_original_and_fallback_metrics_accurately(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify About Project shows 94.59%/0.2001 only for root model and hides them for Stage 8H."""
    from streamlit.testing.v1 import AppTest

    def _run_about_page() -> None:
        from pages_app.about import render_about

        render_about()

    # 1. Root original checkpoint active (verified on local workspace)
    if (ROOT_DIR / "models" / "phytovision_17species_final.keras").is_file():
        at_root = AppTest.from_function(_run_about_page, default_timeout=20)
        at_root.run()
        assert not at_root.exception
        root_html = "\n".join(m.value for m in at_root.markdown)
        assert "phytovision_17species_final.keras" in root_html
        assert "models/phytovision_17species_final.keras" in root_html
        assert "94.59%" in root_html
        assert "0.2001" in root_html

    # 2. Simulate Streamlit Cloud fallback (Stage 8H active)
    monkeypatch.setattr(
        model_utils,
        "MODEL_PATH",
        ROOT_DIR / "submission_app" / "models" / "stage8h_best_model.keras",
    )
    monkeypatch.setattr(
        model_utils,
        "CLASS_PATH",
        ROOT_DIR / "submission_app" / "models" / "class_names_17.txt",
    )
    at_fb = AppTest.from_function(_run_about_page, default_timeout=20)
    at_fb.run()
    assert not at_fb.exception
    fb_html = "\n".join(m.value for m in at_fb.markdown)
    assert "stage8h_best_model.keras" in fb_html
    assert "submission_app/models/stage8h_best_model.keras" in fb_html
    assert "submission_app/models/class_names_17.txt" in fb_html
    assert "Stage 8H checkpoint loaded" in fb_html
    assert "evaluation metrics not independently verified." in fb_html
    assert "94.59%" not in fb_html
    assert "0.2001" not in fb_html
