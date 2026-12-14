"""
PhytoVision — Home / Dashboard page (Stitch Botanical AI Design System)
"""
from __future__ import annotations

import streamlit as st

from model_utils import format_species_name, get_active_model_info, load_class_names
from ui.components import (
    render_alert,
    render_badge,
    render_card,
    render_footer,
    render_hero,
    render_kpi_card,
    render_section_heading,
)
from ui.sidebar import navigate_to


def render_home() -> None:
    # ── Botanical Hero Section ───────────────────────────────────────────────
    render_hero(
        title="PhytoVision",
        subtitle=(
            "AI-based multi-part plant identification and botanical information system. "
            "Upload a photograph of a leaf, flower, stem, or fruit to classify 17 supported "
            "species with MobileNetV2 and explore verified botanical records."
        ),
        badge_text="🌿 Modern Botanical AI · 17 Supported Species",
    )

    # ── Primary CTA & Introduction Split ─────────────────────────────────────
    intro_col, kpi_col = st.columns([1.65, 1], gap="large")

    with intro_col:
        render_card(
            title="Identify Plants Across Four Botanical Parts",
            body=(
                "PhytoVision maps leaves, flowers, stems, and fruits of the same plant to one "
                "unified species label using a fine-tuned MobileNetV2 classifier. Alongside "
                "Top-3 model scores and entropy-based uncertainty checks, PhytoVision retrieves "
                "scientific taxonomy, uses, cultivation notes, and cautions from plants.json."
            ),
        )
        cta1, cta2 = st.columns([1, 1])
        with cta1:
            st.button(
                "🔍  Identify a Plant",
                type="primary",
                width="stretch",
                on_click=navigate_to,
                args=("Identify Plant",),
            )
        with cta2:
            st.button(
                "📚  Browse 17 Species",
                type="secondary",
                width="stretch",
                on_click=navigate_to,
                args=("Plant Information",),
            )

    with kpi_col:
        k1, k2 = st.columns(2)
        with k1:
            render_kpi_card("17", "Supported Species")
            render_kpi_card("92.69%", "Stage 8H Internal Test (n=2,148)")
        with k2:
            render_kpi_card("4 Parts", "Leaf · Flower · Stem · Fruit")
            render_kpi_card("MobileNetV2", "224×224 RGB Backbone")

    # ── Three-Step How It Works ──────────────────────────────────────────────
    render_section_heading(
        "How PhytoVision Works",
        "Three transparent steps from photograph upload to botanical reference.",
    )
    step_cols = st.columns(3, gap="medium")
    steps = [
        (
            "01",
            "Upload Plant Photo",
            "Provide a clear JPG, JPEG, or PNG photograph focusing on a single leaf, flower, stem, or fruit.",
        ),
        (
            "02",
            "MobileNetV2 Analysis",
            "The image is converted to 224×224 RGB and scored across 17 species with softmax entropy uncertainty.",
        ),
        (
            "03",
            "Species & Botanical Profile",
            "Review Top-3 probabilities, uncertainty status, and verified cultivation and caution details from plants.json.",
        ),
    ]
    for col, (num, title, desc) in zip(step_cols, steps):
        with col:
            render_card(title=title, body=desc, step_label=num)

    # ── Featured Supported Plant Species (Actual 17 Classes) ─────────────────
    render_section_heading(
        "17 Supported Plant Species",
        "Closed-set classifier trained exclusively on these 17 species.",
    )
    try:
        species_names = [format_species_name(n) for n in load_class_names()]
    except Exception:
        species_names = [
            "Apple", "Banana", "Chikku", "Coconut", "Dragon Fruit", "Grapes",
            "Guava", "Jackfruit", "Lemon", "Mango", "Neem", "Orange",
            "Papaya", "Pineapple", "Pomegranate", "Strawberry", "Watermelon",
        ]

    badges_html = "".join(render_badge(f"🌿 {s}", "status") for s in species_names)
    st.markdown(f'<div class="pv-card">{badges_html}</div>', unsafe_allow_html=True)

    # ── Supported Plant Parts ────────────────────────────────────────────────
    render_section_heading(
        "Supported Plant Parts",
        "Fruit and flower photographs perform strongest; leaf and stem recognition remain limited.",
    )
    part_cols = st.columns(4, gap="medium")
    parts = [
        ("🍃", "Leaf", "Foliage venation, margins, and blade shape cues."),
        ("🌸", "Flower", "Distinctive blossoms, petals, and stamen structures."),
        ("🌿", "Stem", "Twigs, branches, and bark context (lower accuracy)."),
        ("🍎", "Fruit", "Mature fruit traits with strongest model confidence."),
    ]
    for col, (icon, pname, pdesc) in zip(part_cols, parts):
        with col:
            render_card(title=pname, body=pdesc, icon=icon)

    # ── Technology Introduction & Reliability Note ───────────────────────────
    render_section_heading(
        "Technology & Reliability",
        "Built with Python, Streamlit, TensorFlow/Keras MobileNetV2, and Pillow.",
    )
    render_alert(
        "Predictions are probabilistic estimates over 17 known classes. Unsupported plants or "
        "non-plant objects still receive a forced softmax score; always verify uncertainty indicators.",
        variant="warning",
    )

    # ── Footer ───────────────────────────────────────────────────────────────
    render_footer(get_active_model_info())
