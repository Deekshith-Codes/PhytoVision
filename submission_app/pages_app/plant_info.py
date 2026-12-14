"""
PhytoVision — Plant Information Directory page (Stitch Botanical AI Design System)
"""

from __future__ import annotations

from html import escape
import streamlit as st

from model_utils import get_active_model_info, load_plants_json, load_plants_metadata
from pages_app.identify import render_botanical_cards
from ui.components import render_alert, render_footer, render_hero, render_section_heading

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


def _select_plant(name: str) -> None:
    """Callback to select a plant profile from the directory grid."""
    st.session_state["plant_info_select"] = name


def _matches_query(plant: dict, query: str) -> bool:
    """Match plant record against common name, scientific name, family, category, or Hindi name."""
    if not query:
        return True
    q = query.strip().lower()
    other = plant.get("other_names", {})
    hindi = other.get("hindi", "") if isinstance(other, dict) else ""
    haystack = " ".join(
        str(plant.get(field, ""))
        for field in ("common_name", "scientific_name", "family", "category", "plant_type")
    ) + f" {hindi}"
    return q in haystack.lower()


def render_plant_info() -> None:
    render_hero(
        title="Plant Information",
        subtitle=(
            "Browse verified botanical, medicinal, and cultivation profiles for all "
            "17 supported species from plants.json."
        ),
        badge_text="📚 Botanical Directory · 17 Species",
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

    active_info = get_active_model_info()

    # ── Search & Quick Selector ──────────────────────────────────────────────
    render_section_heading(
        "Search & Browse Species",
        f"{len(plants)} verified botanical profiles available.",
    )

    search_col, select_col = st.columns([1.2, 1], gap="medium")
    with search_col:
        query = st.text_input(
            "Search plant species",
            placeholder="Search by common name, scientific name, or family (e.g., Mango, Rutaceae)…",
            key="plant_info_search",
        )

    filtered = [p for p in plants if _matches_query(p, query)]

    if not filtered:
        render_alert(
            f"No plant profiles matched '{query}'. Try searching by common name (e.g., Apple, Banana, Neem) "
            "or clear the search box to browse all 17 species.",
            variant="info",
        )
        render_footer(active_info)
        return

    filtered_names = [p.get("common_name", f"Plant {i+1}") for i, p in enumerate(filtered)]
    if st.session_state.get("plant_info_select") not in filtered_names:
        st.session_state["plant_info_select"] = filtered_names[0]

    with select_col:
        selected_name = st.selectbox(
            "Selected botanical profile",
            filtered_names,
            key="plant_info_select",
            format_func=lambda n: f"{PLANT_ICONS.get(n, '🌿')}  {n}",
        )

    # ── Browseable Plant Directory Grid ──────────────────────────────────────
    render_section_heading(
        f"Plant Directory ({len(filtered)} of {len(plants)} Shown)",
        "Select any species card below to inspect its full botanical profile.",
    )

    for row_start in range(0, len(filtered), 3):
        row_items = filtered[row_start : row_start + 3]
        cols = st.columns(3, gap="medium")
        for col, info in zip(cols, row_items):
            cname = info.get("common_name", "Unknown")
            sci = info.get("scientific_name", "N/A")
            fam = info.get("family", "N/A")
            cat = info.get("category", "N/A")
            icon = PLANT_ICONS.get(cname, "🌿")
            is_active = cname == selected_name
            with col:
                st.markdown(
                    f"""
                    <div class="pv-dir-card">
                        <div class="pv-dir-title">{icon} {escape(cname)}</div>
                        <div class="pv-dir-sci">{escape(sci)}</div>
                        <p class="pv-dir-meta"><b>Family:</b> {escape(fam)} · {escape(cat)}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.button(
                    "✓ Viewing Profile" if is_active else "View Profile",
                    key=f"dir_btn_{cname}",
                    type="primary" if is_active else "secondary",
                    width="stretch",
                    on_click=_select_plant,
                    args=(cname,),
                )

    # ── Selected Botanical Profile ───────────────────────────────────────────
    st.markdown("---")
    selected_info = next(
        (p for p in plants if p.get("common_name") == selected_name),
        None,
    )
    if selected_info is None:
        st.error(f"❌ Information for '{selected_name}' not found in plants.json.")
        render_footer(active_info)
        return

    render_section_heading(
        f"{PLANT_ICONS.get(selected_name, '🌿')} {selected_name} — Botanical Profile",
        f"Scientific name: {selected_info.get('scientific_name', 'N/A')} · Family: {selected_info.get('family', 'N/A')}",
    )

    render_botanical_cards(selected_info)

    disclaimer = metadata.get(
        "disclaimer",
        "Botanical and medicinal entries are for general informational purposes only and are not medical advice.",
    )
    render_alert(disclaimer, variant="warning")
    render_footer(active_info)
