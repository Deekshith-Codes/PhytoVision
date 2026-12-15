"""
PhytoVision — Reusable UI components aligned with the Figma Design System
"""
from __future__ import annotations

import html
from pathlib import Path
from typing import Any, Dict, Optional

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent


def resolve_species_asset(rel_path: Optional[str]) -> Optional[Path]:
    """Return an existing file Path for a repository-relative image path, or None."""
    if not rel_path:
        return None
    cand = ROOT_DIR / rel_path
    return cand if cand.is_file() else None


def render_page_header(
    icon: str,
    title: str,
    subtitle: str,
    eyebrow: Optional[str] = None,
    light: bool = False,
) -> None:
    """Render a consistent top header or hero banner."""
    e_title = html.escape(title)
    e_sub = html.escape(subtitle)
    eyebrow_html = (
        f'<div class="pv-eyebrow">{html.escape(eyebrow)}</div>' if eyebrow else ""
    )
    if light:
        st.markdown(
            f"""
            <div class="pv-hero-light">
                {eyebrow_html}
                <h1>{icon} {e_title}</h1>
                <p>{e_sub}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div class="phyto-header">
                <div style="font-size:2.4rem; margin-bottom:0.25rem;">{icon}</div>
                {eyebrow_html}
                <h1>{e_title}</h1>
                <p>{e_sub}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_stat_card(value: str, label: str) -> None:
    """Render a numeric metric card styled with JetBrains Mono metrics."""
    st.markdown(
        f"""
        <div class="pv-stat-card">
            <div class="pv-stat-value">{html.escape(value)}</div>
            <div class="pv-stat-label">{html.escape(label)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_part_card(
    part_name: str,
    part_icon: str,
    part_data: Dict[str, Any],
    species_label: str,
) -> None:
    """
    Render one plant-part visual card (Leaf, Flower, Stem, or Fruit) inside a bordered card.
    Shows a verified species-specific photograph when available, or a clearly labelled placeholder.
    """
    title = str(part_data.get("title") or f"{part_name} Characteristics")
    desc = str(part_data.get("description") or "Botanical characteristics for this part.")
    is_na = bool(part_data.get("not_applicable"))
    img_path = resolve_species_asset(part_data.get("image_path"))

    with st.container(border=True):
        if img_path is not None:
            st.image(str(img_path), width="stretch")
            badge = f'<span class="pv-pill">{part_icon} Verified {html.escape(part_name)}</span>'
        elif is_na:
            st.markdown(
                f"""
                <div class="pv-part-placeholder">
                    <div style="font-size:1.75rem;">{part_icon}</div>
                    <strong>Not applicable</strong>
                    <span>{html.escape(species_label)} does not produce standard {html.escape(part_name.lower())}s; stems function photosynthetically.</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            badge = f'<span class="pv-pill pv-badge-na">{part_icon} Not applicable</span>'
        else:
            st.markdown(
                f"""
                <div class="pv-part-placeholder">
                    <div style="font-size:1.75rem;">{part_icon}</div>
                    <strong>Verified {html.escape(part_name)} photo unavailable</strong>
                    <span>No verified {html.escape(species_label)} {html.escape(part_name.lower())} image is present in the dataset.</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            badge = f'<span class="pv-pill pv-badge-warn">{part_icon} {html.escape(part_name)} · Image unavailable</span>'

        st.markdown(
            f"""
            {badge}
            <h4 style="color:var(--pv-green-dark); margin:0.45rem 0 0.25rem; font-size:0.98rem;">
                {html.escape(title)}
            </h4>
            <p style="font-size:0.84rem; color:var(--pv-text-secondary); line-height:1.5; margin:0;">
                {html.escape(desc)}
            </p>
            """,
            unsafe_allow_html=True,
        )


def render_variety_card(variety: Dict[str, Any], species_label: str) -> None:
    """
    Render a fruit variety card with its verified photograph (when available) or explicit placeholder.
    """
    vname = str(variety.get("name") or "Cultivar")
    vorigin = str(variety.get("origin_or_region") or "")
    vchar = str(variety.get("characteristics") or "")
    vcap = str(variety.get("image_caption") or "")
    img_path = resolve_species_asset(variety.get("image_path"))

    with st.container(border=True):
        if img_path is not None:
            st.image(str(img_path), width="stretch", caption=vcap or None)
        else:
            st.markdown(
                f"""
                <div class="pv-part-placeholder" style="min-height:115px; padding:1rem;">
                    <div style="font-size:1.5rem;">🍈</div>
                    <strong>Cultivar photograph unavailable</strong>
                    <span>Verified {html.escape(species_label)} variety photo is not stored separately.</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        origin_html = (
            f'<div class="info-label" style="margin-bottom:0.2rem;">{html.escape(vorigin)}</div>'
            if vorigin
            else ""
        )
        st.markdown(
            f"""
            <h4 style="color:var(--pv-green-dark); margin:0.2rem 0 0.25rem; font-size:1rem;">
                {html.escape(vname)}
            </h4>
            {origin_html}
            <p style="font-size:0.86rem; color:var(--pv-text-primary); line-height:1.55; margin:0;">
                {html.escape(vchar)}
            </p>
            """,
            unsafe_allow_html=True,
        )
