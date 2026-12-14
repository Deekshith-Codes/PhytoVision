"""
PhytoVision — AI-Based Multi-Part Plant Identification System
Main Streamlit application entry point.
"""

import streamlit as st

# ── Page configuration (must be first Streamlit call) ──────────────────────
st.set_page_config(
    page_title="PhytoVision — AI Plant Identification",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Internal modules ─────────────────────────────────────────────────────────
from ui.styles import inject_css
from ui.sidebar import render_sidebar
from pages_app.home import render_home
from pages_app.identify import render_identify
from pages_app.plant_info import render_plant_info
from pages_app.about import render_about

# ── Inject global CSS ────────────────────────────────────────────────────────
inject_css()

# ── Navigation ────────────────────────────────────────────────────────────────
page = render_sidebar()

# ── Route to page ─────────────────────────────────────────────────────────────
if page == "Home":
    render_home()
elif page == "Identify Plant":
    render_identify()
elif page == "Plant Information":
    render_plant_info()
elif page == "About Project":
    render_about()
