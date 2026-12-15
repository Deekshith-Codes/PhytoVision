"""
PhytoVision — Identify Plant page

Supports the 17-species MobileNetV2 model (phytovision_17species_final.keras)
where all parts of a species (leaf, flower, stem, fruit) share one species label.
"""

from __future__ import annotations

import html

import streamlit as st
from PIL import Image

from model_utils import (
    _MAX_ENTROPY,
    format_species_name,
    get_plant_info,
    get_species_enrichment,
    load_class_names,
    load_plants_json,
    load_plants_metadata,
    predict,
)
from ui.components import render_page_header, render_variety_card, resolve_species_asset
from ui.floating_chat import set_active_plant_context
from ui.sidebar import navigate_to


def _render_guidance_panel(class_names: list[str]) -> None:
    """Persistent guidance panel shown above the uploader."""
    species_list = " · ".join(format_species_name(name) for name in class_names)
    st.markdown(
        f"""
        <div class="guidance-panel">
            <div class="guidance-title">📋 Supported Scope &amp; Upload Guidance</div>
            <div class="guidance-grid">
                <div class="guidance-item">
                    <span class="guidance-icon">🌿</span>
                    <span><b>17 Supported Species:</b> {species_list}</span>
                </div>
                <div class="guidance-item">
                    <span class="guidance-icon">🍃</span>
                    <span><b>Supported Parts:</b> Leaf · Flower · Stem · Fruit (unified under one species label)</span>
                </div>
                <div class="guidance-item">
                    <span class="guidance-icon">📷</span>
                    <span><b>Image Tips:</b> Clear focus · Good lighting · Single plant part prominent · JPG / JPEG / PNG</span>
                </div>
                <div class="guidance-item">
                    <span class="guidance-icon">⚠️</span>
                    <span><b>Closed-Set Limitation:</b> The model cannot identify every plant species. Any unsupported plant or non-plant image will still receive a forced score from the 17 trained classes.</span>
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
        title = "🔎 Status: <b>Concentrated Softmax Score (Not a Verified Identification)</b>"

    st.markdown(
        f"""
        <div class="ood-banner {css_cls}">
            <div class="ood-banner-title">{title}</div>
            <div class="ood-banner-body">{msg}</div>
            <div class="ood-meta">
                Entropy: {entropy:.2f} / {_MAX_ENTROPY:.2f} bits ({ef * 100:.0f}%) ·
                Top-1 vs Top-2 margin: {margin * 100:.1f}% ·
                Limitation: Softmax probability is not proof of correctness and cannot reject unsupported species on its own.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_result_card(plant: str, conf: float, uncertainty_level: str) -> None:
    """Render the predicted species card."""
    badge_color = {
        "low": "var(--green-mid)",
        "moderate": "#e65100",
        "high": "#b71c1c",
    }.get(uncertainty_level, "var(--green-mid)")

    subtitle = (
        "Uncertain closest match among 17 supported species"
        if uncertainty_level in ("moderate", "high")
        else "Top predicted species among 17 supported classes"
    )

    st.markdown(
        f"""
        <div class="prediction-card">
            <div style="font-size:0.78rem; text-transform:uppercase;
                        letter-spacing:0.6px; color:#4a6741; font-weight:600;
                        margin-bottom:0.25rem;">
                {subtitle}
            </div>
            <div class="result-row">
                <div>
                    <div class="plant-name">🌿 {plant}</div>
                    <div class="plant-part">17-Species Unified Classifier (Leaf / Flower / Stem / Fruit)</div>
                </div>
                <div>
                    <span class="confidence" style="background:{badge_color};">
                        Probability: {conf * 100:.1f}%
                    </span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_top3(top3: list[tuple[str, float]], uncertainty_level: str) -> None:
    """Render top-3 predictions as labelled progress bars."""
    st.markdown(
        '<div class="subsection-label">Top 3 Predictions</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='font-size:0.78rem; color:#4a6741; margin:0 0 0.5rem;'>"
        "Raw softmax probabilities across the 17 supported species — "
        "<b>not</b> a guarantee that the image belongs to one of these species."
        "</p>",
        unsafe_allow_html=True,
    )
    for rank, (label, score) in enumerate(top3):
        display_name = format_species_name(label)
        pct = score * 100
        bar_pct = min(int(pct), 100)
        bar_color = (
            "var(--orange-warn)" if uncertainty_level != "low" and rank == 0
            else "var(--green-mid)"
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
            f'<div class="evidence-note">⚠️ <b>Caution:</b> {cautions}</div>',
            unsafe_allow_html=True,
        )


def render_species_enrichment_extras(enrichment: dict | None, species_label: str = "") -> None:
    """Render verified fruit varieties and official botanical reference links."""
    if not enrichment:
        return

    varieties = enrichment.get("fruit_varieties", [])
    if enrichment.get("is_fruit_crop") and varieties:
        st.markdown(
            '<p class="section-title">🍈 Known Fruit Varieties &amp; Cultivars</p>',
            unsafe_allow_html=True,
        )
        cols = st.columns(min(2, len(varieties)), gap="medium")
        for idx, variety in enumerate(varieties):
            with cols[idx % len(cols)]:
                render_variety_card(variety, species_label or "Species")
    elif enrichment.get("variety_note"):
        st.markdown(
            f"""
            <div class="info-card">
                <span class="pv-pill pv-badge-na">Not applicable</span>
                <p style="margin-top:0.4rem;">{html.escape(enrichment['variety_note'])}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    refs = enrichment.get("reference_links", [])
    if refs:
        st.markdown(
            '<p class="section-title">🔗 Official Botanical Reference Links</p>',
            unsafe_allow_html=True,
        )
        anchors = " · ".join(
            f'<a href="{html.escape(r["url"], quote=True)}" target="_blank" '
            f'rel="noopener noreferrer">{html.escape(r["label"])} ↗</a>'
            for r in refs
            if r.get("label") and r.get("url")
        )
        if anchors:
            st.markdown(
                f'<div class="info-card"><p>{anchors}</p></div>',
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

    st.markdown(
        '<p class="section-title">📖 Botanical Information (Reference Only)</p>',
        unsafe_allow_html=True,
    )

    is_confirmed_low = (
        user_status == "Yes — it belongs to one of the 17 supported species"
        and uncertainty_level == "low"
    )

    enrichment = get_species_enrichment(top_class)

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
        render_species_enrichment_extras(enrichment, plant)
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
            render_species_enrichment_extras(enrichment, plant)

    if disclaimer_text:
        st.markdown(
            f'<div class="disclaimer">ℹ️ {disclaimer_text}</div>',
            unsafe_allow_html=True,
        )


def render_identify() -> None:
    render_page_header(
        "🔍",
        "Identify Plant Species",
        "Upload a clear JPG, JPEG, or PNG photo of a leaf, flower, stem, or fruit from any of the 17 supported species.",
        eyebrow="MOBILENETV2 17-SPECIES CLASSIFIER",
    )

    # ── Warm caches early ────────────────────────────────────────────────────
    try:
        class_names = load_class_names()
        load_plants_json()
        metadata = load_plants_metadata()
    except (FileNotFoundError, ValueError) as exc:
        st.error(f"⚠️ Setup error: {exc}")
        return

    _render_guidance_panel(class_names)

    st.markdown(
        """
        <div class="disclaimer">
            ⚠️ <b>Model Scope &amp; Reliability Notice:</b> PhytoVision uses a MobileNetV2 model
            trained on <b>17 specific plant species</b> (94.59% accuracy on 2,257 evaluated test images).
            It cannot identify plants outside these 17 species, and softmax probabilities are not proof
            of correctness. Do <b>not</b> use results for medical, agricultural, or safety-critical decisions.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if "uploader_key" not in st.session_state:
        st.session_state["uploader_key"] = 0

    # ── Uploader ─────────────────────────────────────────────────────────────
    st.markdown(
        '<p class="section-title">Upload Plant Image</p>',
        unsafe_allow_html=True,
    )

    uploaded = st.file_uploader(
        "Choose an image file",
        type=["jpg", "jpeg", "png"],
        key=f"plant_uploader_{st.session_state['uploader_key']}",
        help="Upload a clear JPG, JPEG, or PNG photograph of a leaf, flower, stem, or fruit.",
        label_visibility="collapsed",
    )

    if uploaded is None:
        st.session_state.pop("last_prediction", None)
        st.session_state.pop("last_image_key", None)
        st.markdown(
            """
            <div class="upload-zone">
                <div style="font-size:3rem;">📷</div>
                <p style="color:#4a6741; margin:0.3rem 0 0;">
                    Drag and drop or click <b>Browse files</b> above
                </p>
                <p style="font-size:0.8rem; color:#888; margin-top:0.3rem;">
                    JPG · JPEG · PNG
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    # ── Validate image ───────────────────────────────────────────────────────
    try:
        image = Image.open(uploaded)
        image.verify()
        uploaded.seek(0)
        image = Image.open(uploaded)
        image.load()
    except Exception:
        st.error(
            "❌ The uploaded file is not a valid or readable image. "
            "Please upload a valid JPG, JPEG, or PNG file."
        )
        return

    image_key = f"{uploaded.name}:{uploaded.size}"
    if st.session_state.get("last_image_key") != image_key:
        st.session_state.pop("last_prediction", None)
        st.session_state["last_image_key"] = image_key

    # ── Image preview + controls ─────────────────────────────────────────────
    img_col, ctrl_col = st.columns([1, 1])

    with img_col:
        st.markdown(
            '<p class="section-title">Uploaded Image</p>',
            unsafe_allow_html=True,
        )
        st.image(image, width="stretch", caption=uploaded.name)

    with ctrl_col:
        st.markdown(
            '<p class="section-title">Run Identification</p>',
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="info-card">
                <p>
                    Click <b>Identify Plant</b> to run the 17-species MobileNetV2 model
                    (224 × 224 RGB input). Any plant part — leaf, flower, stem, or fruit —
                    maps to its species label.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        btn_col1, btn_col2 = st.columns([2, 1])
        with btn_col1:
            identify_btn = st.button("🔍  Identify Plant", width="stretch")
        with btn_col2:
            reset_btn = st.button("🗑️  Clear / Reset", width="stretch", type="secondary")

    if reset_btn:
        st.session_state.pop("last_prediction", None)
        st.session_state.pop("last_image_key", None)
        st.session_state["uploader_key"] += 1
        st.rerun()

    if identify_btn:
        with st.spinner("🌿 Analysing image with MobileNetV2 …"):
            try:
                st.session_state["last_prediction"] = predict(image)
            except FileNotFoundError as exc:
                st.error(f"⚠️ Model file error: {exc}")
                return
            except Exception as exc:
                st.error(f"❌ Prediction failed: {exc}")
                return

    result = st.session_state.get("last_prediction")
    if not result:
        return

    plant = result["plant"]
    conf = result["confidence"]
    top3 = result["top3"]
    top_class = result["top_class"]
    uncertainty = result["uncertainty"]
    uncertainty_level = uncertainty["level"]

    st.markdown("---")
    st.markdown(
        '<p class="section-title">🌱 Prediction &amp; Reliability</p>',
        unsafe_allow_html=True,
    )

    _render_uncertainty_banner(uncertainty)

    info = get_plant_info(top_class)
    active_name = info.get("common_name", plant) if info else plant
    set_active_plant_context(active_name)

    enrichment_top = get_species_enrichment(top_class)
    ref_img = resolve_species_asset(enrichment_top.get("image_path"))
    res_col, score_col = st.columns([1.1, 1], gap="medium")
    with res_col:
        _render_result_card(plant, conf, uncertainty_level)
        if ref_img is not None or info is not None:
            with st.container(border=True):
                rc1, rc2 = st.columns([1, 2.2], gap="small")
                with rc1:
                    if ref_img is not None:
                        st.image(str(ref_img), width="stretch", caption=f"Reference: {active_name}")
                    else:
                        st.markdown(
                            '<div class="pv-part-placeholder" style="min-height:80px;"><strong>No ref image</strong></div>',
                            unsafe_allow_html=True,
                        )
                with rc2:
                    sci_sub = info.get("scientific_name", "") if info else ""
                    st.markdown(
                        f"**{html.escape(active_name)}** *(<i>{html.escape(sci_sub)}</i>)*  \n"
                        "Explore full 4-part photos (Leaf, Flower, Stem, Fruit) & cultivars:",
                        unsafe_allow_html=True,
                    )
                    if st.button(f"📚 Open Full {active_name} Profile →", key="id_jump_profile", type="secondary"):
                        st.session_state["pv_pending_species"] = active_name
                        navigate_to("Plant Information")
                        st.rerun()
    with score_col:
        _render_top3(top3, uncertainty_level)

    # ── User species confirmation ────────────────────────────────────────────
    st.markdown("---")
    st.markdown(
        '<p class="section-title">✅ Confirm Supported Species</p>',
        unsafe_allow_html=True,
    )
    user_status = st.radio(
        "Does your uploaded image belong to one of the 17 supported plant species?",
        [
            "Not sure / Unverified",
            "Yes — it belongs to one of the 17 supported species",
            "No — it is a different plant or object",
        ],
        key=f"confirm_{image_key}",
    )

    disclaimer_text = metadata.get("disclaimer", "")
    _render_botanical_section(
        info=info,
        plant=plant,
        top_class=top_class,
        uncertainty_level=uncertainty_level,
        user_status=user_status,
        disclaimer_text=disclaimer_text,
    )
