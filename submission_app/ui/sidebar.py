"""
PhytoVision — Sidebar navigation
"""

import streamlit as st

PAGES = ["Home", "Identify Plant", "Plant Information", "About Project"]

PAGE_ICONS = {
    "Home": "🏠",
    "Identify Plant": "🔍",
    "Plant Information": "📚",
    "About Project": "ℹ️",
}


def navigate_to(page_name: str) -> None:
    """Callback to switch the active sidebar page before widget instantiation."""
    if page_name in PAGES:
        st.session_state["nav_page"] = page_name


def render_sidebar() -> str:
    if "nav_page" not in st.session_state or st.session_state["nav_page"] not in PAGES:
        st.session_state["nav_page"] = "Home"

    with st.sidebar:
        st.markdown(
            """
            <div style='text-align:center; padding: 0.9rem 0 1.1rem;'>
                <div style='font-size:2.6rem; line-height:1;'>🌿</div>
                <div style='font-family:"Crimson Pro",Georgia,serif;
                            font-size:1.65rem; font-weight:700;
                            color:#FFFFFF; letter-spacing:0.4px; margin-top:0.35rem;'>
                    PhytoVision
                </div>
                <div style='font-size:0.78rem; opacity:0.85; margin-top:2px;'>
                    AI Botanical Identification
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("---")
        st.markdown(
            "<p style='font-size:0.72rem; opacity:0.75; "
            "text-transform:uppercase; letter-spacing:1px; margin-bottom:0.4rem;'>"
            "Navigation</p>",
            unsafe_allow_html=True,
        )

        selected = st.radio(
            "nav",
            PAGES,
            key="nav_page",
            format_func=lambda p: f"{PAGE_ICONS[p]}  {p}",
            label_visibility="collapsed",
        )

        st.markdown("---")
        from model_utils import get_active_model_info

        active_info = get_active_model_info()
        mode_tag = "Fallback" if active_info.get("is_fallback") else "Stage 8H"
        st.markdown(
            """
            <div style='font-size:0.76rem; opacity:0.86; line-height:1.6;'>
                <b>17 Supported Species</b><br>
                Apple · Banana · Chikku<br>
                Coconut · Dragon Fruit · Grapes<br>
                Guava · Jackfruit · Lemon<br>
                Mango · Neem · Orange<br>
                Papaya · Pineapple · Pomegranate<br>
                Strawberry · Watermelon<br><br>
                <b>Supported Parts</b><br>
                🍃 Leaf · 🌸 Flower · 🌿 Stem* · 🍎 Fruit<br>
                <span style='font-size:0.68rem; opacity:0.85;'>*Stem &amp; Leaf accuracy remain limited</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"<div class='phyto-footer'>PhytoVision v2.0 ({mode_tag})<br>17-Species MobileNetV2</div>",
            unsafe_allow_html=True,
        )

    return selected
