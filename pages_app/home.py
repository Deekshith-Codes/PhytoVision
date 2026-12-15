"""
PhytoVision — Home Dashboard (Figma Botanical Redesign)
"""

from __future__ import annotations

import html
import streamlit as st

from model_utils import get_species_enrichment, load_plants_json
from ui.components import render_stat_card, resolve_species_asset
from ui.floating_chat import open_floating_chat, set_active_plant_context
from ui.sidebar import navigate_to

FEATURED_SPECIES = ["Mango", "Banana", "Neem", "Dragon Fruit"]


def _open_species_profile(common_name: str) -> None:
    st.session_state["pv_pending_species"] = common_name
    navigate_to("Plant Information")
    st.rerun()


def render_home() -> None:
    set_active_plant_context(None)
    # 1. Hero Banner (Figma Desktop Home)
    with st.container(border=True):
        st.markdown(
            """
            <div class="pv-eyebrow">MOBILENETV2 · 17 SPECIES · 4 PLANT PARTS</div>
            <h1 style="font-family:'Playfair Display',Georgia,serif; color:var(--pv-green-dark);
                       font-size:2.15rem; margin:0 0 0.45rem; line-height:1.2;">
                🌿 Botanical Identification &amp; Plant Knowledge
            </h1>
            <p style="color:var(--pv-text-secondary); font-size:0.97rem; line-height:1.6; max-width:780px;">
                Identify leaves, flowers, stems, or fruits across <b>17 verified plant species</b> using our
                fine-tuned MobileNetV2 classifier, explore four-part visual profiles and cultivars, or chat
                with the context-aware <b>Botanical Assistant</b> at bottom-right.
            </p>
            """,
            unsafe_allow_html=True,
        )
        c_cta1, c_cta2, c_cta3, _ = st.columns([1.65, 1.85, 1.75, 0.95], gap="small")
        with c_cta1:
            if st.button("🔍 Identify a Plant", key="home_cta_identify", type="primary", width="stretch"):
                navigate_to("Identify Plant")
                st.rerun()
        with c_cta2:
            if st.button("📚 Browse 17 Species", key="home_cta_info", type="secondary", width="stretch"):
                navigate_to("Plant Information")
                st.rerun()
        with c_cta3:
            if st.button("💬 Open Assistant", key="home_cta_chat", type="secondary", width="stretch"):
                open_floating_chat()
                st.rerun()

    # 2. Real Project Statistics Strip
    stat_cols = st.columns(4, gap="medium")
    stats = [
        ("17", "Trained Plant Species"),
        ("4", "Plant Parts (Leaf, Flower, Stem, Fruit)"),
        ("94.59%", "Internal Test Accuracy (2,257 imgs)"),
        ("MobileNetV2", "Transfer-Learning CNN"),
    ]
    for col, (val, lbl) in zip(stat_cols, stats):
        with col:
            render_stat_card(val, lbl)

    # 3. Featured Plant Species with verified species photos
    try:
        plants = load_plants_json()
    except Exception:
        plants = []
    plant_by_name = {p.get("common_name", ""): p for p in plants}

    st.markdown(
        '<p class="section-title">🌟 Featured Plant Species</p>',
        unsafe_allow_html=True,
    )
    feat_cols = st.columns(4, gap="medium")
    for col, sp_name in zip(feat_cols, FEATURED_SPECIES):
        info = plant_by_name.get(sp_name, {})
        enr = get_species_enrichment(sp_name)
        img_path = resolve_species_asset(enr.get("image_path"))
        sci = info.get("scientific_name", "")
        cat = info.get("category", "Botanical crop")

        with col:
            with st.container(border=True):
                if img_path is not None:
                    st.image(str(img_path), width="stretch")
                else:
                    st.markdown(
                        '<div class="pv-part-placeholder" style="min-height:110px;">'
                        '<strong>Preview unavailable</strong></div>',
                        unsafe_allow_html=True,
                    )
                st.markdown(
                    f"""
                    <h4 style="color:var(--pv-green-dark); margin:0.35rem 0 0.15rem;">{html.escape(sp_name)}</h4>
                    <p style="font-size:0.8rem; color:var(--pv-text-secondary); margin:0 0 0.55rem;">
                        <i>{html.escape(sci)}</i> · {html.escape(cat)}
                    </p>
                    """,
                    unsafe_allow_html=True,
                )
                if st.button("View Profile →", key=f"feat_view_{sp_name}", type="secondary", width="stretch"):
                    _open_species_profile(sp_name)

    # 4. Explore Plant Categories (grounded strictly in plants.json `category` field)
    if plants:
        st.markdown(
            '<p class="section-title">🗂️ Explore Plant Categories</p>',
            unsafe_allow_html=True,
        )
        categories = sorted({p.get("category", "Other") for p in plants if p.get("category")})
        selected_cat = st.selectbox(
            "Filter supported species by category:",
            ["All Categories"] + categories,
            key="home_category_filter",
        )
        filtered = (
            plants
            if selected_cat == "All Categories"
            else [p for p in plants if p.get("category") == selected_cat]
        )

        grid_cols = st.columns(4, gap="small")
        for idx, p in enumerate(filtered):
            cname = p.get("common_name", "")
            sci = p.get("scientific_name", "")
            with grid_cols[idx % 4]:
                if st.button(
                    f"🌿 {cname}",
                    key=f"cat_jump_{cname}",
                    help=f"{cname} ({sci})",
                    type="secondary",
                    width="stretch",
                ):
                    _open_species_profile(cname)

    # 5. Four Supported Plant Parts Summary
    st.markdown(
        '<p class="section-title">🔬 Four-Part Botanical Classification</p>',
        unsafe_allow_html=True,
    )
    parts_cols = st.columns(4, gap="medium")
    parts = [
        ("🍃", "Leaf", "Photosynthetic foliage structure, margins, and venation."),
        ("🌸", "Flower", "Blossom morphology, bracts, and inflorescence traits."),
        ("🌿", "Stem", "Woody bark, cladodes, shoots, and branching patterns."),
        ("🍎", "Fruit", "Mature fruit structures and verified cultivar varieties."),
    ]
    for col, (icon, name, desc) in zip(parts_cols, parts):
        with col:
            st.markdown(
                f"""
                <div class="pv-card" style="text-align:center;">
                    <div style="font-size:1.9rem; margin-bottom:0.25rem;">{icon}</div>
                    <h3>{name}</h3>
                    <p>{desc}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown(
        """
        <div class="disclaimer">
            ⚠️ <b>Scope Note:</b> PhytoVision's classifier recognises only the 17 trained species listed above.
            Use <b>Global Plant Search</b> for external plant lookup via GBIF and Kew POWO. Do not use predictions
            for medical or safety-critical decisions.
        </div>
        """,
        unsafe_allow_html=True,
    )
