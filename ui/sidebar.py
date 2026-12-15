"""
PhytoVision — Navigation compatibility shim (routes cleanly to Left-Edge Radial Navigation)
"""
from __future__ import annotations

from ui.radial_nav import PAGES, navigate_to, render_radial_nav

PAGE_ICONS = {
    "Home": "🏠",
    "Identify Plant": "🔍",
    "Plant Information": "📚",
    "Global Plant Search": "🌍",
    "About Project": "ℹ️",
}


def render_sidebar() -> str:
    """Backward-compatible wrapper returning the active page from radial navigation."""
    return render_radial_nav()
