"""End-to-end Streamlit AppTest for Identify Plant upload, prediction, and result layout."""

from __future__ import annotations

import io
import os
import sys
import tempfile
from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("KERAS_HOME", str(Path(tempfile.gettempdir()) / "phytovision_keras_test"))

import model_utils  # noqa: E402


class _FakeUploadedFile(io.BytesIO):
    """Minimal UploadedFile-compatible buffer for Streamlit AppTest."""

    def __init__(self, data: bytes, name: str) -> None:
        super().__init__(data)
        self.name = name
        self.size = len(data)


def _run_identify_page() -> None:
    from pages_app.identify import render_identify

    render_identify()


@pytest.mark.parametrize("use_stage8h_fallback", [False, True])
def test_identify_plant_end_to_end_upload_and_predict(
    monkeypatch: pytest.MonkeyPatch,
    use_stage8h_fallback: bool,
) -> None:
    """Simulate uploading mango.jpg and clicking Identify Plant; assert result + Top-3 render without NameError."""
    if use_stage8h_fallback:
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
    elif not (ROOT_DIR / "models" / "phytovision_17species_final.keras").is_file():
        pytest.skip("Original root model not present on disk.")

    model_utils.load_model.clear()
    model_utils.load_class_names.clear()

    img_bytes = (ROOT_DIR / "assets" / "species" / "mango.jpg").read_bytes()

    def _fake_file_uploader(*args, **kwargs):  # noqa: ANN002, ANN003
        return _FakeUploadedFile(img_bytes, name="mango.jpg")

    monkeypatch.setattr(st, "file_uploader", _fake_file_uploader)

    at = AppTest.from_function(_run_identify_page, default_timeout=45)
    at.run()
    assert not at.exception

    identify_btns = [b for b in at.button if "Identify Plant" in b.label]
    assert len(identify_btns) == 1, "Identify Plant button should render after image upload."

    identify_btns[0].click()
    at.run()

    assert not at.exception, f"Unexpected exception after Identify Plant click: {at.exception}"

    rendered_md = "\n".join(m.value for m in at.markdown)
    assert "Prediction &amp; Reliability" in rendered_md
    assert "prediction-card" in rendered_md
    assert "Mango" in rendered_md
    assert "Top 3 Predictions" in rendered_md
    assert "Confirm Supported Species" in rendered_md
    assert len(at.radio) >= 1

    model_utils.load_model.clear()
    model_utils.load_class_names.clear()
