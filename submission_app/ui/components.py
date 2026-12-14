"""
PhytoVision — Reusable Streamlit UI Components
Aligned with the Stitch Botanical AI Design System tokens in ui/styles.py.
"""
from __future__ import annotations

from html import escape
from typing import Any, Dict

import streamlit as st


def render_hero(
    title: str,
    subtitle: str,
    badge_text: str | None = None,
) -> None:
    """Render the shared Stitch botanical hero banner."""
    badge_html = (
        f'<div class="pv-hero-badge">{escape(badge_text)}</div>'
        if badge_text
        else ""
    )
    st.markdown(
        f"""
        <div class="pv-hero">
            {badge_html}
            <h1 class="pv-hero-title">{escape(title)}</h1>
            <p class="pv-hero-subtitle">{escape(subtitle)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_heading(title: str, subtitle: str | None = None) -> None:
    """Render a consistent Crimson Pro section title with optional Lato subtitle."""
    st.markdown(
        f'<h2 class="pv-section-title">{escape(title)}</h2>',
        unsafe_allow_html=True,
    )
    if subtitle:
        st.markdown(
            f'<p class="pv-section-sub">{escape(subtitle)}</p>',
            unsafe_allow_html=True,
        )


def render_badge(text: str, variant: str = "status") -> str:
    """Return HTML for a Stitch badge ('status', 'numeric', or 'warning')."""
    cls_map = {
        "status": "pv-badge-status",
        "numeric": "pv-badge-numeric",
        "warning": "pv-badge-warning",
    }
    cls = cls_map.get(variant, "pv-badge-status")
    return f'<span class="{cls}">{escape(text)}</span>'


def render_alert(message: str, variant: str = "info") -> None:
    """Render a Stitch info or warning alert banner."""
    cls = "pv-alert-warning" if variant == "warning" else "pv-alert-info"
    icon = "⚠️" if variant == "warning" else "ℹ️"
    st.markdown(
        f"""
        <div class="pv-alert {cls}" role="alert">
            <span>{icon}</span>
            <span>{escape(message)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_card(
    title: str,
    body: str,
    step_label: str | None = None,
    icon: str | None = None,
) -> None:
    """Render a Stitch elevated card."""
    top_html = ""
    if step_label:
        top_html += f'<div class="pv-step-num">{escape(step_label)}</div>'
    if icon:
        top_html += f'<div style="font-size:1.65rem; margin-bottom:0.4rem;">{escape(icon)}</div>'
    st.markdown(
        f"""
        <div class="pv-card">
            {top_html}
            <h3>{escape(title)}</h3>
            <p>{escape(body)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(value: str, label: str) -> None:
    """Render a compact Stitch KPI card with Spline Sans Mono value."""
    st.markdown(
        f"""
        <div class="pv-kpi-card">
            <div class="pv-kpi-val">{escape(value)}</div>
            <div class="pv-kpi-lbl">{escape(label)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_footer(active_info: Dict[str, Any]) -> None:
    """Render the shared page footer with active model checkpoint metadata."""
    mode_tag = "Fallback" if active_info.get("is_fallback") else "Stage 8H"
    ckpt = escape(str(active_info.get("name", "stage8h_best_model.keras")))
    st.markdown(
        f"""
        <footer class="pv-app-footer">
            <span><b>PhytoVision</b> · AI-Based Multi-Part Plant Identification (17 Species · MobileNetV2)</span>
            <span class="pv-mono">Active model: {escape(mode_tag)} ({ckpt})</span>
        </footer>
        """,
        unsafe_allow_html=True,
    )
