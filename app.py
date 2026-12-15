"""
PhytoVision — AI-Based Multi-Part Plant Identification System
Main Streamlit application entry point.
"""

import streamlit as st

# ── Page configuration (must be first Streamlit call) ──────────────────────
st.set_page_config(
    page_title="PhytoVision",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Internal modules ─────────────────────────────────────────────────────────
from ui.styles import inject_css
from ui.radial_nav import render_radial_nav
from ui.floating_chat import render_floating_chatbot
from pages_app.home import render_home
from pages_app.identify import render_identify
from pages_app.plant_info import render_plant_info
from pages_app.plant_search import render_plant_search
from pages_app.about import render_about

# ── Inject global CSS ────────────────────────────────────────────────────────
inject_css()

# ── Left-Edge Semicircular Radial Navigation (5 primary pages) ──────────────
page = render_radial_nav()

# ── Route to page ─────────────────────────────────────────────────────────────
if page == "Home":
    render_home()
elif page == "Identify Plant":
    render_identify()
elif page == "Plant Information":
    render_plant_info()
elif page == "Global Plant Search":
    render_plant_search()
elif page == "About Project":
    render_about()

# ── Persistent Global Floating Botanical Assistant (RIGHT side) ──────────────
render_floating_chatbot()
