"""
PhytoVision — Plant Information page (Figma Botanical Redesign)
Displays species hero profile, 4 verified plant-part visual cards (Leaf, Flower, Stem, Fruit),
botanical & cultivation details, separate fruit varieties gallery, and reference links.
"""

from __future__ import annotations

import html
import streamlit as st

from model_utils import get_species_enrichment, load_plants_json, load_plants_metadata
from pages_app.identify import render_botanical_cards
from ui.components import (
    render_page_header,
    render_part_card,
    render_variety_card,
    resolve_species_asset,
)
from ui.floating_chat import open_floating_chat, set_active_plant_context

PLANT_ICONS = {
    "Apple": "🍎",
    "Banana": "🍌",
    "Chikku (Sapodilla)": "🥝",
    "Coconut": "🥥",
    "Dragon Fruit": "🐉",
    "Grapes": "🍇",
    "Guava": "🍈",
    "Jackfruit": "🍈",
    "Lemon": "🍋",
    "Mango": "🥭",
    "Neem": "🌳",
    "Orange": "🍊",
    "Papaya": "🌴",
    "Pineapple": "🍍",
    "Pomegranate": "🍎",
    "Strawberry": "🍓",
    "Watermelon": "🍉",
}

PART_ORDER = [
    ("Leaf", "🍃"),
    ("Flower", "🌸"),
    ("Stem", "🌿"),
    ("Fruit", "🍎"),
]


def _render_species_hero(selected_name: str, info: dict, enrichment: dict) -> None:
    """Render top species banner with larger photograph, scientific name, and assistant trigger."""
    img_path = resolve_species_asset(enrichment.get("image_path"))
    icon = PLANT_ICONS.get(selected_name, "🌿")
    sci_name = info.get("scientific_name", "N/A")
    family = info.get("family", "N/A")
    ptype = info.get("plant_type", "N/A")
    cat = info.get("category", "N/A")
    native = info.get("native_region", "N/A")
    hindi = (info.get("other_names") or {}).get("hindi", "")

    with st.container(border=True):
        img_col, meta_col = st.columns([1, 2.1], gap="large")
        with img_col:
            if img_path is not None:
                st.image(
                    str(img_path),
                    width="stretch",
                    caption=f"{selected_name} ({sci_name})",
                )
            else:
                st.markdown(
                    f"""
                    <div class="pv-part-placeholder" style="min-height:200px;">
                        <div style="font-size:2.4rem;">{icon}</div>
                        <strong>Species image unavailable</strong>
                        <span>Verified photograph pending for {html.escape(selected_name)}.</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with meta_col:
            hindi_badge = f" · Hindi: {html.escape(hindi)}" if hindi else ""
            st.markdown(
                f"""
                <div class="pv-eyebrow">VERIFIED BOTANICAL PROFILE{hindi_badge}</div>
                <h2 style="font-family:'Playfair Display',Georgia,serif; color:var(--pv-green-dark);
                           font-size:1.85rem; margin:0 0 0.25rem;">
                    {icon} {html.escape(selected_name)}
                </h2>
                <p style="font-size:1.02rem; color:var(--pv-green-fresh); margin:0 0 0.75rem; font-weight:600;">
                    <i>{html.escape(sci_name)}</i> &nbsp;·&nbsp; Family: {html.escape(family)}
                </p>
                <div class="info-grid" style="margin-bottom:0.85rem;">
                    <div class="info-item">
                        <span class="info-label">Plant Type</span>
                        <span class="info-value">{html.escape(ptype)}</span>
                    </div>
                    <div class="info-item">
                        <span class="info-label">Category</span>
                        <span class="info-value">{html.escape(cat)}</span>
                    </div>
                    <div class="info-item">
                        <span class="info-label">Native Region</span>
                        <span class="info-value">{html.escape(native)}</span>
                    </div>
                    <div class="info-item">
                        <span class="info-label">Parts Used</span>
                        <span class="info-value">{html.escape(", ".join(info.get("parts_used", [])) or "N/A")}</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(
                f"💬 Ask Botanical Assistant about {selected_name}",
                key="pv_ask_about_selected",
                type="secondary",
            ):
                set_active_plant_context(selected_name)
                open_floating_chat()
                st.rerun()


def render_plant_info() -> None:
    render_page_header(
        "📚",
        "Plant Information Directory",
        "Explore verified species profiles, four plant-part visuals (Leaf, Flower, Stem, Fruit), cultivars, and cultivation guides.",
        eyebrow="17 VERIFIED SPECIES PROFILES",
    )

    try:
        plants = load_plants_json()
        metadata = load_plants_metadata()
    except FileNotFoundError as exc:
        st.error(f"⚠️ Could not load plant data: {exc}")
        return
    except Exception as exc:
        st.error(f"❌ Unexpected error loading plant data: {exc}")
        return

    if not plants:
        st.error("❌ No plant records found in plants.json.")
        return

    plant_names = [p.get("common_name", f"Plant {i+1}") for i, p in enumerate(plants)]

    # Support programmatic jump from Home or Identify Plant
    if "pv_pending_species" in st.session_state:
        pending_sp = st.session_state.pop("pv_pending_species")
        if pending_sp in plant_names:
            st.session_state["pv_plant_info_selector"] = pending_sp

    st.markdown(
        f'<p class="section-title">Select a Plant Species ({len(plants)} Profiles)</p>',
        unsafe_allow_html=True,
    )
    selected_name = st.selectbox(
        "Choose a plant to view its complete botanical profile:",
        plant_names,
        key="pv_plant_info_selector",
        format_func=lambda n: f"{PLANT_ICONS.get(n, '🌿')}  {n}",
    )

    selected_info = next(
        (p for p in plants if p.get("common_name") == selected_name),
        None,
    )
    if selected_info is None:
        st.error(f"❌ Information for '{selected_name}' not found in plants.json.")
        return

    # Pass active selected species to the global floating chatbot
    set_active_plant_context(selected_name)
    enrichment = get_species_enrichment(selected_name)

    # 1. Top Hero Profile (larger photo + scientific name)
    _render_species_hero(selected_name, selected_info, enrichment)

    # 2. Four Plant-Part Sections: Leaf, Flower, Stem, Fruit
    st.markdown(
        '<p class="section-title">🔬 Four Plant-Part Visual Morphology (Leaf · Flower · Stem · Fruit)</p>',
        unsafe_allow_html=True,
    )
    part_map = enrichment.get("plant_parts") or {}
    part_cols = st.columns(4, gap="medium")
    for col, (part_name, part_icon) in zip(part_cols, PART_ORDER):
        with col:
            render_part_card(
                part_name=part_name,
                part_icon=part_icon,
                part_data=part_map.get(part_name, {}),
                species_label=selected_name,
            )

    # 3. Uses, Compounds & Cultivation Guide
    st.markdown(
        '<p class="section-title">📖 Uses, Compounds &amp; Cultivation Guide</p>',
        unsafe_allow_html=True,
    )
    render_botanical_cards(selected_info)

    # 4. Separate Fruit Varieties & Cultivars Section
    st.markdown(
        '<p class="section-title">🍈 Fruit Varieties &amp; Cultivars</p>',
        unsafe_allow_html=True,
    )
    varieties = enrichment.get("fruit_varieties", [])
    if enrichment.get("is_fruit_crop") and varieties:
        cols_per_row = min(3, len(varieties))
        for start in range(0, len(varieties), cols_per_row):
            row_cols = st.columns(cols_per_row, gap="medium")
            for col, variety in zip(row_cols, varieties[start : start + cols_per_row]):
                with col:
                    render_variety_card(variety, selected_name)
    else:
        note = enrichment.get(
            "variety_note",
            "Edible culinary fruit cultivars are not applicable to this species.",
        )
        st.markdown(
            f"""
            <div class="info-card">
                <span class="pv-pill pv-badge-na">Not applicable</span>
                <p style="margin-top:0.45rem;">{html.escape(note)}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # 5. Official Botanical Reference Links
    refs = enrichment.get("reference_links", [])
    if refs:
        st.markdown(
            '<p class="section-title">🔗 Official Botanical Reference Links</p>',
            unsafe_allow_html=True,
        )
        links_html = " &nbsp;·&nbsp; ".join(
            f'<a href="{html.escape(r["url"], quote=True)}" target="_blank" '
            f'rel="noopener noreferrer">{html.escape(r["label"])} ↗</a>'
            for r in refs
            if r.get("label") and r.get("url")
        )
        if links_html:
            st.markdown(
                f'<div class="info-card"><p>{links_html}</p></div>',
                unsafe_allow_html=True,
            )

    st.markdown("---")
    with st.expander("📋 Quick Directory of All 17 Plant Profiles"):
        for info in plants:
            cname = info.get("common_name", "?")
            icon = PLANT_ICONS.get(cname, "🌿")
            st.markdown(
                f'<p class="section-title">{icon} {html.escape(cname)} '
                f'<span style="font-weight:400; font-size:0.95rem;">(<i>{html.escape(info.get("scientific_name", ""))}</i>)</span></p>',
                unsafe_allow_html=True,
            )
            render_botanical_cards(info)
            st.markdown("---")

    disclaimer = metadata.get(
        "disclaimer",
        "Botanical and medicinal entries are for general informational purposes only and are not medical advice.",
    )
    st.markdown(
        f'<div class="disclaimer">ℹ️ {html.escape(disclaimer)}</div>',
        unsafe_allow_html=True,
    )
