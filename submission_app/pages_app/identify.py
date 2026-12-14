"""
PhytoVision (Submission Build) — Identify Plant & Prediction Result page

Supports the 17-species Stage 8H MobileNetV2 model (with fallback to
phytovision_17species_final.keras) where all parts of a species share one label.
"""

from __future__ import annotations

import hashlib
import streamlit as st
from PIL import Image, ImageOps

from model_utils import (
    _MAX_ENTROPY,
    format_species_name,
    get_active_model_info,
    get_plant_info,
    load_class_names,
    load_plants_json,
    load_plants_metadata,
    predict,
)
from ui.components import render_alert, render_footer, render_hero, render_section_heading

MAX_UPLOAD_BYTES = 15 * 1024 * 1024  # 15 MB guard


def _reset_identify_state() -> None:
    """Clear uploaded image, prediction, and confirmation state."""
    st.session_state.pop("last_prediction", None)
    st.session_state.pop("last_image_key", None)
    for k in [k for k in list(st.session_state.keys()) if k.startswith("confirm_")]:
        st.session_state.pop(k, None)
    st.session_state["uploader_key"] = st.session_state.get("uploader_key", 0) + 1
    st.rerun()


def _render_guidance_panel(class_names: list[str]) -> None:
    """Persistent guidance panel shown above the uploader."""
    species_list = " · ".join(format_species_name(name) for name in class_names)
    st.markdown(
        f"""
        <div class="guidance-panel">
            <div class="guidance-title">📋 Supported Scope &amp; Upload Guidance</div>
            <div class="guidance-grid">
                <div class="guidance-item">
                    <span><b>17 Supported Species:</b> {species_list}</span>
                </div>
                <div class="guidance-item">
                    <span><b>Plant Parts:</b> Fruit &amp; Flower strongest; Leaf &amp; Stem accuracy remain experimental/limited</span>
                </div>
                <div class="guidance-item">
                    <span><b>Image Tips:</b> Clear focus · Good lighting · Single plant part prominent · JPG / JPEG / PNG</span>
                </div>
                <div class="guidance-item">
                    <span><b>Closed-Set Limitation:</b> The model cannot identify every plant species. Unsupported plants or non-plant images still receive a forced score from the 17 trained classes.</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_uncertainty_banner(uncertainty: dict) -> None:
    """Render advisory uncertainty & softmax-limitation banner above the result card."""
    level = uncertainty["level"]
    entropy = uncertainty["entropy"]
    ef = uncertainty["entropy_fraction"]
    margin = uncertainty["margin"]
    msg = uncertainty["message"]

    if level == "high":
        css_cls = "ood-high"
        title = "⚠️ Status: <b>High Uncertainty — Unverified Closest Match</b>"
    elif level == "moderate":
        css_cls = "ood-mid"
        title = "⚠️ Status: <b>Moderate Uncertainty — Verify Visually</b>"
    else:
        css_cls = "ood-ok"
        title = "🔎 Status: <b>Concentrated Model Score (Not a Verified Identification)</b>"

    st.markdown(
        f"""
        <div class="ood-banner {css_cls}" role="alert">
            <div class="ood-banner-title">{title}</div>
            <div class="ood-banner-body">{msg}</div>
            <div class="ood-meta">
                Entropy: {entropy:.2f} / {_MAX_ENTROPY:.2f} bits ({ef * 100:.0f}%) ·
                Top-1 vs Top-2 margin: {margin * 100:.1f}% ·
                Limitation: Model score is not proof of correctness and cannot reject unsupported species on its own.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_result_card(plant: str, conf: float, uncertainty_level: str) -> None:
    """Render the predicted species card with Stitch typography and honest score label."""
    badge_color = {
        "low": "var(--pv-primary)",
        "moderate": "var(--pv-warning)",
        "high": "var(--pv-error)",
    }.get(uncertainty_level, "var(--pv-primary)")

    subtitle = (
        "Uncertain closest match among 17 supported species"
        if uncertainty_level in ("moderate", "high")
        else "Top predicted species among 17 supported classes"
    )

    st.markdown(
        f"""
        <div class="prediction-card">
            <div style="font-size:0.75rem; text-transform:uppercase;
                        letter-spacing:0.6px; color:var(--pv-text-muted); font-weight:700;
                        margin-bottom:0.35rem;">
                {subtitle}
            </div>
            <div class="result-row">
                <div>
                    <div class="plant-name">🌿 {plant}</div>
                    <div class="plant-part">17-Species Unified Classifier (Leaf / Flower / Stem / Fruit)</div>
                </div>
                <div>
                    <span class="confidence" style="background:{badge_color};">
                        Model Score: {conf * 100:.1f}%
                    </span>
                </div>
            </div>
            <div style="margin-top:0.75rem; padding-top:0.65rem; border-top:1px solid var(--pv-outline-variant);
                        font-size:0.82rem; color:var(--pv-warning-text);">
                ⚠️ <b>AI Estimate:</b> Probabilistic MobileNetV2 score — predictions can be incorrect. Verify visually before relying on results.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_top3(top3: list[tuple[str, float]], uncertainty_level: str) -> None:
    """Render top-3 predictions as labelled progress bars."""
    st.markdown(
        '<div class="subsection-label" style="margin-top:1rem;">Top 3 Model Scores</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='font-size:0.80rem; color:var(--pv-text-muted); margin:0 0 0.55rem;'>"
        "Relative softmax scores across the 17 supported species — "
        "<b>not</b> a guarantee of correctness."
        "</p>",
        unsafe_allow_html=True,
    )
    for rank, (label, score) in enumerate(top3):
        display_name = format_species_name(label)
        pct = score * 100
        bar_pct = min(int(pct), 100)
        bar_color = (
            "var(--pv-warning)" if uncertainty_level != "low" and rank == 0
            else "var(--pv-primary)" if rank == 0
            else "var(--pv-primary-container)"
        )
        st.markdown(
            f"""
            <div class="score-row">
                <span class="score-label">{display_name}</span>
                <div class="score-bar-bg">
                    <div class="score-bar-fill"
                         style="width:{bar_pct}%; background:{bar_color};"></div>
                </div>
                <span class="score-pct">{pct:.1f}%</span>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_botanical_cards(info: dict) -> None:
    """Render botanical information strictly from existing fields in plants.json."""
    common_name = info.get("common_name", "N/A")
    other_names = info.get("other_names", {})
    hindi_name = other_names.get("hindi") if isinstance(other_names, dict) else None
    parts_used = info.get("parts_used", [])
    key_compounds = info.get("key_compounds", [])
    uses = info.get("uses", {})
    cultivation = info.get("cultivation", {})
    cautions = info.get("cautions", "")

    other_name_html = (
        f"""
        <div class="info-item">
            <span class="info-label">Other Names (Hindi)</span>
            <span class="info-value">{hindi_name}</span>
        </div>
        """
        if hindi_name
        else ""
    )

    st.markdown(
        f"""
        <div class="info-card">
            <h3>🌿 {common_name}</h3>
            <div class="info-grid">
                <div class="info-item">
                    <span class="info-label">Scientific Name</span>
                    <span class="info-value"><i>{info.get('scientific_name', 'N/A')}</i></span>
                </div>
                <div class="info-item">
                    <span class="info-label">Botanical Family</span>
                    <span class="info-value">{info.get('family', 'N/A')}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">Plant Type</span>
                    <span class="info-value">{info.get('plant_type', 'N/A')}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">Category</span>
                    <span class="info-value">{info.get('category', 'N/A')}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">Native Region</span>
                    <span class="info-value">{info.get('native_region', 'N/A')}</span>
                </div>
                {other_name_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if parts_used or key_compounds:
        parts_str = ", ".join(parts_used) if parts_used else "N/A"
        compounds_str = ", ".join(key_compounds) if key_compounds else "N/A"
        st.markdown(
            f"""
            <div class="info-card">
                <h3>🧬 Parts Used &amp; Key Compounds</h3>
                <p><b>Parts Used:</b> {parts_str}</p>
                <p style="margin-top:0.4rem;"><b>Key Compounds:</b> {compounds_str}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if isinstance(uses, dict) and uses:
        uses_items = []
        if uses.get("medicinal"):
            uses_items.append(f"<li><b>Medicinal / Nutritional:</b> {uses['medicinal']}</li>")
        if uses.get("ecological"):
            uses_items.append(f"<li><b>Ecological:</b> {uses['ecological']}</li>")
        if uses.get("agricultural"):
            uses_items.append(f"<li><b>Agricultural:</b> {uses['agricultural']}</li>")
        if uses_items:
            st.markdown(
                f"""
                <div class="info-card">
                    <h3>🌱 Uses</h3>
                    <ul>{''.join(uses_items)}</ul>
                </div>
                """,
                unsafe_allow_html=True,
            )

    if isinstance(cultivation, dict) and cultivation:
        label_map = [
            ("watering", "Watering"),
            ("fertilizers", "Fertilizers"),
            ("sunlight", "Sunlight"),
            ("growth_habit_and_time_to_bearing", "Growth & Bearing"),
            ("fruiting_season_and_pollination", "Fruiting & Pollination"),
            ("typical_lifespan", "Typical Lifespan"),
            ("pruning_and_care", "Pruning & Care"),
            ("mangalore_climate_note", "Coastal Climate Note"),
        ]
        cult_items = [
            f"<li><b>{title}:</b> {cultivation[key]}</li>"
            for key, title in label_map
            if cultivation.get(key)
        ]
        if cult_items:
            st.markdown(
                f"""
                <div class="info-card">
                    <h3>🌦️ Cultivation &amp; Care</h3>
                    <ul>{''.join(cult_items)}</ul>
                </div>
                """,
                unsafe_allow_html=True,
            )

    if cautions:
        st.markdown(
            f'<div class="caution-note">⚠️ <b>Caution:</b> {cautions}</div>',
            unsafe_allow_html=True,
        )


def _render_botanical_section(
    info: dict | None,
    plant: str,
    top_class: str,
    uncertainty_level: str,
    user_status: str,
    disclaimer_text: str,
) -> None:
    """Display botanical info safely without misleading users on unsupported plants."""
    if user_status == "No — it is a different plant or object":
        st.markdown(
            """
            <div class="ood-info-warn">
                🚫 <b>Unsupported Plant / Object Selected:</b> Because you indicated this
                image does not belong to the 17 supported species, botanical details for the
                forced closest match are withheld to avoid misleading results.
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    if info is None:
        st.warning(
            f"⚠️ **{plant}** (`{top_class}`) is one of the 17 trained model classes, "
            "but no matching botanical profile was found in `plants.json`."
        )
        return

    render_section_heading(
        "Botanical Information Summary",
        "Reference data retrieved from plants.json.",
    )

    is_confirmed_low = (
        user_status == "Yes — it belongs to one of the 17 supported species"
        and uncertainty_level == "low"
    )

    if is_confirmed_low:
        st.markdown(
            f"""
            <div class="ood-info-caution">
                ℹ️ Showing botanical reference profile for <b>{plant}</b>.
                Please verify visually — deep learning models can still misclassify between species.
            </div>
            """,
            unsafe_allow_html=True,
        )
        render_botanical_cards(info)
    else:
        st.markdown(
            f"""
            <div class="ood-info-warn">
                ⚠️ <b>Unverified / Uncertain Match:</b> This profile corresponds to the model's
                closest match (<b>{plant}</b>), <b>not</b> a confirmed identification.
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.expander(
            f"View reference profile for {plant} (Unverified)",
            expanded=(uncertainty_level != "high"),
        ):
            render_botanical_cards(info)

    if disclaimer_text:
        render_alert(disclaimer_text, variant="warning")


def render_identify() -> None:
    render_hero(
        title="Identify Plant",
        subtitle=(
            "Upload a clear photograph of a leaf, flower, stem, or fruit from any of the "
            "17 supported species to run MobileNetV2 classification and view botanical records."
        ),
        badge_text="🔍 MobileNetV2 Classifier · JPG / JPEG / PNG",
    )

    # ── Warm caches early ────────────────────────────────────────────────────
    try:
        class_names = load_class_names()
        load_plants_json()
        metadata = load_plants_metadata()
    except (FileNotFoundError, ValueError, OSError):
        st.error("⚠️ Setup error: Could not load model configuration or botanical records.")
        return

    _render_guidance_panel(class_names)
    active_info = get_active_model_info()
    model_label = "Original Fallback" if active_info.get("is_fallback") else "Stage 8H"

    render_alert(
        f"Model Scope & Reliability Notice ({model_label}): PhytoVision is trained on 17 specific "
        "plant species (92.69% internal grouped test Top-1 on 2,148 images; 49.21% on 189 iNaturalist "
        "& 51.76% on 85 Wikimedia consulted benchmarks). Fruit and flower recognition is strongest; "
        "leaf and stem accuracy remain limited. Softmax scores are not proof of correctness; do not "
        "use results for medical, agricultural, or safety-critical decisions.",
        variant="warning",
    )

    if "uploader_key" not in st.session_state:
        st.session_state["uploader_key"] = 0

    # ── Uploader ─────────────────────────────────────────────────────────────
    render_section_heading(
        "Upload Photograph",
        "Drag and drop a plant image or click Browse files (JPG, JPEG, or PNG · max 15 MB).",
    )

    uploaded = st.file_uploader(
        "Upload Photograph (JPG, JPEG, PNG)",
        type=["jpg", "jpeg", "png"],
        key=f"plant_uploader_{st.session_state['uploader_key']}",
        help="Upload a clear JPG, JPEG, or PNG photograph of a leaf, flower, stem, or fruit.",
        label_visibility="collapsed",
    )

    if uploaded is None:
        st.session_state.pop("last_prediction", None)
        st.session_state.pop("last_image_key", None)
        render_alert(
            "Drag and drop an image above or click Browse files to upload a JPG, JPEG, or PNG photograph (max 15 MB).",
            variant="info",
        )
        render_footer(active_info)
        return

    if uploaded.size > MAX_UPLOAD_BYTES:
        st.error("❌ The uploaded file exceeds the 15 MB limit. Please upload a smaller JPG or PNG image.")
        render_footer(active_info)
        return

    # ── Validate image & normalize EXIF orientation ──────────────────────────
    try:
        image = Image.open(uploaded)
        image.verify()
        uploaded.seek(0)
        image = Image.open(uploaded)
        image.load()
        image = ImageOps.exif_transpose(image)
    except Image.DecompressionBombError:
        st.error("❌ The uploaded image resolution is too large to process safely.")
        render_footer(active_info)
        return
    except Exception:
        st.error(
            "❌ The uploaded file is not a valid or readable image. "
            "Please upload a valid JPG, JPEG, or PNG file."
        )
        render_footer(active_info)
        return

    image_hash = hashlib.sha256(uploaded.getvalue()).hexdigest()[:16]
    image_key = f"{uploaded.name}:{uploaded.size}:{image_hash}"
    if st.session_state.get("last_image_key") != image_key:
        st.session_state.pop("last_prediction", None)
        st.session_state["last_image_key"] = image_key

    result = st.session_state.get("last_prediction")

    # ── State 1: Image Preview & Action Controls (before prediction) ─────────
    if not result:
        img_col, ctrl_col = st.columns([1, 1], gap="large")
        with img_col:
            render_section_heading("Uploaded Image Preview")
            st.image(image, width="stretch", caption=uploaded.name)

        with ctrl_col:
            render_section_heading("Run Identification")
            st.markdown(
                """
                <div class="pv-card">
                    <h3>Ready for MobileNetV2 Analysis</h3>
                    <p>
                        Click <b>Identify Plant</b> to preprocess this image to <b>224 × 224 RGB</b>
                        and score it across all 17 supported plant species.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            btn_col1, btn_col2 = st.columns([1.4, 1])
            with btn_col1:
                identify_btn = st.button("🔍  Identify Plant", type="primary", width="stretch")
            with btn_col2:
                reset_btn = st.button("🔄  Upload Another Image", type="secondary", width="stretch")

        if reset_btn:
            _reset_identify_state()

        if identify_btn:
            with st.spinner("🌿 Analysing image with MobileNetV2 …"):
                try:
                    st.session_state["last_prediction"] = predict(image)
                    st.rerun()
                except FileNotFoundError:
                    st.error("⚠️ Model checkpoint could not be found. Please check submission_app/models/.")
                    return
                except Exception:
                    st.error("❌ Prediction failed due to an unexpected processing error.")
                    return

        render_footer(active_info)
        return

    # ── State 2: Prediction Result View ──────────────────────────────────────
    plant = result["plant"]
    conf = result["confidence"]
    top3 = result["top3"]
    top_class = result["top_class"]
    uncertainty = result["uncertainty"]
    uncertainty_level = uncertainty["level"]

    st.markdown("---")
    render_section_heading(
        "Prediction Result",
        "Review the AI model score, uncertainty indicators, and botanical profile below.",
    )

    _render_uncertainty_banner(uncertainty)

    res_img_col, res_pred_col = st.columns([1, 1.2], gap="large")
    with res_img_col:
        st.image(image, width="stretch", caption=uploaded.name)
        if st.button("🔄  Upload Another Image", type="secondary", width="stretch"):
            _reset_identify_state()

    with res_pred_col:
        _render_result_card(plant, conf, uncertainty_level)
        _render_top3(top3, uncertainty_level)

    # ── User species confirmation ────────────────────────────────────────────
    st.markdown("---")
    render_section_heading("Confirm Supported Species")
    user_status = st.radio(
        "Does your uploaded image belong to one of the 17 supported plant species?",
        [
            "Not sure / Unverified",
            "Yes — it belongs to one of the 17 supported species",
            "No — it is a different plant or object",
        ],
        key=f"confirm_{image_key}",
    )

    info = get_plant_info(top_class)
    disclaimer_text = metadata.get("disclaimer", "")
    _render_botanical_section(
        info=info,
        plant=plant,
        top_class=top_class,
        uncertainty_level=uncertainty_level,
        user_status=user_status,
        disclaimer_text=disclaimer_text,
    )

    render_footer(active_info)
