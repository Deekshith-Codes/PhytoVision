"""
PhytoVision — About Project page
"""

import html
import streamlit as st

from model_utils import get_active_model_metadata


def render_about() -> None:
    st.markdown(
        """
        <div class="phyto-header">
            <div style="font-size:2.8rem; margin-bottom:0.3rem;">ℹ️</div>
            <h1 style="font-size:2rem;">About PhytoVision</h1>
            <p>Project overview, methodology, and technical details.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<p class="section-title">Project Overview</p>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="info-card">
            <h3>🌿 PhytoVision: AI-Based Multi-Part Plant Identification and Information System</h3>
            <p>
                PhytoVision applies transfer learning with <b>MobileNetV2</b> to classify
                <b>17 plant species</b> from photographs of leaves, flowers, stems, or fruits.
                All plant parts belonging to the same species share one classification label,
                and predictions are paired with botanical, medicinal, and cultivation records
                from <code>plants.json</code>.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<p class="section-title">Technologies Used</p>',
        unsafe_allow_html=True,
    )

    tech_cols = st.columns(3)
    tech = [
        ("🧠", "TensorFlow / Keras", "Deep learning framework used to build, fine-tune, and serve the MobileNetV2 model."),
        ("📱", "MobileNetV2", "Lightweight CNN pre-trained on ImageNet and fine-tuned across 17 plant species."),
        ("🌐", "Streamlit", "Python web framework powering the multi-page interactive UI."),
        ("🖼️", "Pillow (PIL)", "Image loading, RGB conversion, and 224 × 224 resizing."),
        ("🔢", "NumPy", "Array handling and softmax uncertainty calculations."),
        ("🐍", "Python 3", "Core language for training, evaluation, and application logic."),
    ]
    for col_idx, (icon, name, desc) in enumerate(tech):
        with tech_cols[col_idx % 3]:
            st.markdown(
                f"""
                <div class="info-card" style="min-height:140px;">
                    <div style="font-size:1.8rem; margin-bottom:0.4rem;">{icon}</div>
                    <h3>{name}</h3>
                    <p>{desc}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown(
        '<p class="section-title">AI Methodology &amp; Training Details</p>',
        unsafe_allow_html=True,
    )

    col_meth_a, col_meth_b = st.columns(2)
    with col_meth_a:
        st.markdown(
            """
            <div class="info-card">
                <h3>🔄 Two-Phase Transfer Learning</h3>
                <p>
                    <b>Phase 1:</b> MobileNetV2 base frozen; trained custom classification head
                    (GlobalAveragePooling2D + Dropout 0.35 + Dense 17-way softmax) with Adam (lr = 1e-3).
                </p>
                <br>
                <p>
                    <b>Phase 2:</b> Fine-tuned the last 30 layers of MobileNetV2 (keeping BatchNorm
                    layers frozen) with Adam (lr = 1e-5) and square-root inverse-frequency class weights.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    meta = get_active_model_metadata()
    model_filename = html.escape(str(meta["model_filename"]))
    model_path = html.escape(str(meta["model_path"]))
    class_path = html.escape(str(meta["class_path"]))

    if meta["is_original_root"]:
        metrics_html = (
            "<p><b>Test accuracy:</b> 94.59% (2,257 evaluated images; 7 .webp files excluded by loader)</p>\n"
            "<p><b>Test loss:</b> 0.2001</p>"
        )
    elif meta["is_stage8h_fallback"]:
        metrics_html = (
            "<p><b>Evaluation status:</b> Stage 8H checkpoint loaded — "
            "evaluation metrics not independently verified.</p>"
        )
    else:
        metrics_html = (
            "<p><b>Evaluation status:</b> Model checkpoint unavailable on disk.</p>"
        )

    with col_meth_b:
        st.markdown(
            f"""
            <div class="info-card">
                <h3>📊 Model Configuration</h3>
                <p><b>Model file:</b> <code>{model_filename}</code> (<code>{model_path}</code>)</p>
                <p><b>Class labels:</b> <code>{class_path}</code> (17 species)</p>
                <p><b>Input shape:</b> 224 × 224 × 3 (RGB)</p>
                <p><b>Internal normalization:</b> <code>Rescaling(1/127.5, offset=-1)</code></p>
                {metrics_html}
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        '<p class="section-title">Inference Preprocessing Pipeline</p>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="info-card">
            <h3>🔧 Image Preprocessing Steps</h3>
            <ol style="line-height:2; margin:0; padding-left:1.3rem;">
                <li>Validate and open the uploaded JPG, JPEG, or PNG image with Pillow.</li>
                <li>Convert to <b>RGB</b> and resize to <b>224 × 224 pixels</b>.</li>
                <li>Convert to a <b>float32 NumPy array</b> in <code>[0, 255]</code> and add batch dimension <code>(1, 224, 224, 3)</code>.</li>
                <li>The saved Keras model applies its internal <code>Rescaling(1/127.5, offset=-1)</code> layer before MobileNetV2 inference.</li>
                <li>Output 17-class softmax probabilities and compute uncertainty indicators.</li>
            </ol>
        </div>
        """,
        unsafe_allow_html=True,
    )
