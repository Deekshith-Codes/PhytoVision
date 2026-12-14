"""
PhytoVision — About Project page (Stitch Botanical AI Design System)
"""

from __future__ import annotations

from html import escape
import streamlit as st

from model_utils import get_active_model_info
from ui.components import (
    render_alert,
    render_card,
    render_footer,
    render_hero,
    render_kpi_card,
    render_section_heading,
)


def render_about() -> None:
    render_hero(
        title="About PhytoVision",
        subtitle=(
            "Project overview, problem statement, MobileNetV2 transfer learning methodology, "
            "dataset curation, and transparent internal vs. real-world blind evaluation results."
        ),
        badge_text="ℹ️ Technical Overview · Stage 8H MobileNetV2",
    )

    active_info = get_active_model_info()
    mode_label = "Original Fallback" if active_info.get("is_fallback") else "Stage 8H Active"

    # ── 1. Project Introduction & 2. Problem Statement ───────────────────────
    render_section_heading(
        "Project Introduction & Problem Statement",
        "Bridging deep-learning species classification with honest uncertainty communication.",
    )
    intro_col, prob_col = st.columns(2, gap="medium")
    with intro_col:
        render_card(
            title="1. Project Introduction",
            body=(
                "PhytoVision is an AI-based plant species identification and botanical information "
                "application built with Python, TensorFlow/Keras (MobileNetV2), and Streamlit. "
                "It classifies photographs across 17 plant species into one unified species label "
                "and pairs predictions with Shannon-entropy uncertainty indicators and verified "
                "records from plants.json."
            ),
        )
    with prob_col:
        render_card(
            title="2. Problem Statement",
            body=(
                "Field plant identification is challenging when users capture non-fruit parts "
                "(leaves, flowers, or stems) under natural lighting and cluttered backgrounds. "
                "Models trained mostly on harvested fruit struggle to generalize outdoors, and "
                "closed-set softmax classifiers can appear overconfident on unfamiliar species."
            ),
        )

    # ── 3. Project Objectives ────────────────────────────────────────────────
    render_section_heading(
        "Project Objectives",
        "Four engineering goals guiding dataset curation, modeling, and interface design.",
    )
    obj_cols = st.columns(2, gap="medium")
    objectives = [
        (
            "01",
            "Deduplicated, Leakage-Free Dataset",
            "Curate an observation-grouped dataset across 17 plant species with zero cross-split duplicate leakage.",
        ),
        (
            "02",
            "Lightweight MobileNetV2 Classifier",
            "Train a 224×224 RGB transfer-learning model suitable for responsive local CPU and web deployment.",
        ),
        (
            "03",
            "Multi-Source Botanical Diversity",
            "Incorporate visually verified foliage, flower, and stem photographs from iNaturalist and Wikimedia Commons.",
        ),
        (
            "04",
            "Transparent Streamlit Application",
            "Deliver strict image validation, Top-3 model scores, uncertainty warnings, and 17/17 plants.json profiles.",
        ),
    ]
    for idx, (num, title, desc) in enumerate(objectives):
        with obj_cols[idx % 2]:
            render_card(title=title, body=desc, step_label=num)

    # ── 4. How PhytoVision Works ─────────────────────────────────────────────
    render_section_heading(
        "How PhytoVision Works",
        "End-to-end inference pipeline from image upload to botanical reference.",
    )
    st.markdown(
        """
        <div class="pv-card">
            <h3>🔄 Preprocessing &amp; Inference Pipeline</h3>
            <ol style="line-height:1.95; margin:0; padding-left:1.3rem; color:var(--pv-text-muted); font-size:0.93rem;">
                <li>Validate uploaded JPG, JPEG, or PNG files with Pillow (<code>verify()</code>, <code>load()</code>, EXIF orientation, 15 MB limit).</li>
                <li>Convert to <b>RGB</b>, resize to <b>224 × 224</b> pixels, and cast to <code>float32</code> in <code>[0, 255]</code>.</li>
                <li>Run the saved Keras model (<code>stage8h_best_model.keras</code>, fallback <code>phytovision_17species_final.keras</code>) with its internal <code>Rescaling(1/127.5, offset=-1)</code> layer.</li>
                <li>Compute 17-class softmax scores, Top-3 candidates, Shannon entropy, and Top-1 vs. Top-2 margin.</li>
                <li>Retrieve matching species metadata from <code>plants.json</code> alongside reliability notices.</li>
            </ol>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── 5. MobileNetV2 & Transfer Learning Architecture ──────────────────────
    render_section_heading(
        "MobileNetV2 & Transfer Learning Architecture",
        f"Active configuration: {mode_label} ({active_info['name']}).",
    )
    arch_col1, arch_col2 = st.columns(2, gap="medium")
    with arch_col1:
        render_card(
            title="Two-Phase Transfer Learning",
            body=(
                "Phase 1 trains the classification head (GlobalAveragePooling2D, Dropout 0.3, "
                "17-way Dense softmax) on a frozen ImageNet-pretrained MobileNetV2 backbone "
                "(Adam lr=1e-3). Phase 2 fine-tunes the upper 40 layers with BatchNorm layers "
                "frozen at a conservative learning rate (Adam lr=1.5e-5)."
            ),
        )
    with arch_col2:
        st.markdown(
            f"""
            <div class="pv-card">
                <h3>📊 Active Checkpoint Specifications</h3>
                <p><b>Active checkpoint:</b> <span class="pv-mono">{escape(active_info['name'])}</span></p>
                <p><b>Primary model:</b> <span class="pv-mono">stage8h_best_model.keras</span></p>
                <p><b>Fallback model:</b> <span class="pv-mono">phytovision_17species_final.keras</span></p>
                <p><b>Input shape:</b> <span class="pv-mono">224 × 224 × 3 (RGB)</span></p>
                <p><b>Unified Output:</b> 17 species classes (all parts map to one species label; the model does not separately classify plant parts)</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ── 6. Technology Stack ──────────────────────────────────────────────────
    render_section_heading("Technology Stack")
    tech_cols = st.columns(3, gap="medium")
    tech = [
        ("🧠", "TensorFlow / Keras", "Deep learning training, MobileNetV2 fine-tuning, and .keras inference."),
        ("🌐", "Python Streamlit", "Interactive multi-page web interface and session state management."),
        ("🖼️", "Pillow (PIL)", "Safe image verification, EXIF normalization, RGB conversion, and resizing."),
        ("🔢", "NumPy & scikit-learn", "Array preprocessing, macro-F1 metrics, and bootstrap evaluation."),
        ("📚", "plants.json", "Structured 17-species botanical, medicinal, and cultivation profiles."),
        ("🐍", "Python 3", "Core language powering data curation, evaluation, and application logic."),
    ]
    for idx, (icon, name, desc) in enumerate(tech):
        with tech_cols[idx % 3]:
            render_card(title=name, body=desc, icon=icon)

    # ── 7. Dataset Preparation & Development ─────────────────────────────────
    render_section_heading(
        "Dataset Preparation & Development",
        "Iterative deduplication, observation-grouped splitting, and verified multi-source expansion.",
    )
    render_card(
        title="Stage 8G Training & Validation Dataset (15,037 Images)",
        body=(
            "Starting from 14,671 deduplicated baseline images, PhytoVision integrated 366 visually "
            "verified photographs across Stages 7D, 8B, and 8F (iNaturalist and Wikimedia Commons), "
            "reaching 15,037 images (Train: 10,741 · Validation: 2,148 · Internal Test: 2,148) across "
            "17 species with StratifiedGroupKFold grouping and zero cross-split SHA-256 or cluster leakage."
        ),
    )

    # ── 8. Model Evaluation Results ──────────────────────────────────────────
    render_section_heading(
        "Model Evaluation Results",
        "Internal grouped test results are kept strictly separate from real-world blind evaluation.",
    )
    e1, e2, e3 = st.columns(3, gap="medium")
    with e1:
        render_kpi_card("92.69%", "Stage 8H Internal Test Top-1 (n=2,148)")
    with e2:
        render_kpi_card("54.29%", "Stage 9 Blind Subset Top-1 (38/70, Stage 8H)")
    with e3:
        render_kpi_card("80.00%", "Stage 9 Blind Subset Top-3 (Stage 7F)")

    eval_col1, eval_col2 = st.columns(2, gap="medium")
    with eval_col1:
        render_card(
            title="Internal Grouped Test (n = 2,148)",
            body=(
                "Evaluated on the held-out Stage 8G internal grouped test split across all 17 species: "
                "Stage 8H achieved 92.69% Top-1 accuracy (Macro-F1: 0.7916). Consulted external "
                "benchmarks achieved 49.21% on iNaturalist (n=189) and 51.76% on Wikimedia (n=85)."
            ),
        )
    with eval_col2:
        render_card(
            title="Preliminary Stage 9 Blind Evaluation (n = 70)",
            body=(
                "Evaluated on 70 dual-verified team-collected photographs covering only 5 species "
                "(Banana, Coconut, Guava, Mango, Papaya) and 14 populated species-part combinations: "
                "Stage 8H led Top-1 at 54.29% (38/70; Weighted-F1: 0.6246), while Stage 7F achieved "
                "80.00% Top-3. Stem accuracy remained limited at 28.00% (7/25)."
            ),
        )

    # ── 9. Limitations & Future Scope ────────────────────────────────────────
    render_section_heading("Limitations & Future Scope")
    lim_col, fut_col = st.columns(2, gap="medium")
    with lim_col:
        render_card(
            title="Current Limitations",
            body=(
                "Closed-set 17-species classifier (unsupported species receive forced scores); "
                "real-world generalization trails internal test accuracy; stem and leaf accuracy "
                "remain weaker than fruit and flower; Stage 9 blind testing covered only 5 of 17 species "
                "and 70 images, so results do not generalize to all 17 species."
            ),
        )
    with fut_col:
        render_card(
            title="Future Scope",
            body=(
                "Complete dual-reviewer verification of all 301 team photographs and expand blind "
                "collection to all 17 species; collect more in-situ leaf and stem examples; and "
                "explore out-of-distribution rejection thresholds for unsupported plants."
            ),
        )

    render_alert(
        "PhytoVision is an academic prototype for botanical reference only. Do not rely on "
        "model predictions for medical, foraging, or agricultural decisions.",
        variant="warning",
    )

    # ── 10. Project Team Section (Placeholders — no invented details) ────────
    render_section_heading(
        "Project Team",
        "Update placeholders below with verified student and guide details before final submission.",
    )
    t1, t2, t3 = st.columns(3, gap="medium")
    with t1:
        render_card(
            title="[Team Member 1 — Name]",
            body="USN / Reg. No.: [Placeholder] · Role: [Placeholder]",
        )
    with t2:
        render_card(
            title="[Team Member 2 — Name]",
            body="USN / Reg. No.: [Placeholder] · Role: [Placeholder]",
        )
    with t3:
        render_card(
            title="[Project Guide — Name]",
            body="Department: [Placeholder] · Institution: [Placeholder]",
        )

    render_footer(active_info)
