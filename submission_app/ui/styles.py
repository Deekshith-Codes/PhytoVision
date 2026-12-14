"""
PhytoVision — Global CSS injection aligned with Stitch Botanical AI Design System.
"""

import streamlit as st


def inject_css() -> None:
    st.markdown(
        """
<style>
/* ── Google Fonts (Stitch Typography + Fallbacks) ────────────── */
@import url('https://fonts.googleapis.com/css2?family=Crimson+Pro:wght@600;700&family=Lato:wght@400;700&family=Spline+Sans+Mono:wght@500&display=swap');

/* ── Stitch Design System Tokens ─────────────────────────────── */
:root {
    /* Stitch Core Palette */
    --pv-primary: #083823;
    --pv-on-primary: #FFFFFF;
    --pv-primary-container: #234F38;
    --pv-on-primary-container: #CBEAD6;
    --pv-secondary: #516257;
    --pv-on-secondary: #FFFFFF;
    --pv-secondary-container: #D1E5D5;
    --pv-on-secondary-container: #24342A;
    --pv-bg: #F9FAF6;
    --pv-surface-low: #F3F4F0;
    --pv-surface-mid: #EDEEEA;
    --pv-surface-card: #FFFFFF;
    --pv-text: #1A1C1A;
    --pv-text-muted: #414943;
    --pv-outline: #717972;
    --pv-outline-variant: #C1C9C1;
    --pv-warning: #B45309;
    --pv-warning-bg: #FEF3C7;
    --pv-warning-text: #78350F;
    --pv-success: #1B5E3A;
    --pv-error: #BA1A1A;
    --pv-error-bg: #FFDAD6;

    /* Typography */
    --pv-font-display: 'Crimson Pro', Georgia, 'Times New Roman', serif;
    --pv-font-body: 'Lato', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    --pv-font-mono: 'Spline Sans Mono', ui-monospace, SFMono-Regular, Menlo, monospace;

    /* Shapes & Elevation */
    --pv-radius-sm: 6px;
    --pv-radius: 10px;
    --pv-radius-md: 12px;
    --pv-radius-lg: 16px;
    --pv-radius-xl: 24px;
    --pv-radius-pill: 9999px;
    --pv-shadow-sm: 0 2px 10px rgba(8, 56, 35, 0.07);
    --pv-shadow-md: 0 6px 20px rgba(8, 56, 35, 0.11);

    /* Legacy Aliases (preserved for unmigrated pages) */
    --green-dark: var(--pv-primary);
    --green-mid: var(--pv-primary-container);
    --green-light: var(--pv-success);
    --green-pale: var(--pv-secondary-container);
    --green-accent: #A2D1B3;
    --text-primary: var(--pv-text);
    --text-secondary: var(--pv-text-muted);
    --white: var(--pv-surface-card);
    --card-shadow: var(--pv-shadow-sm);
    --radius: var(--pv-radius-lg);
    --orange-warn: var(--pv-warning);
}

/* ── App Shell & Container ───────────────────────────────────── */
html, body, [data-testid="stAppViewContainer"] {
    font-family: var(--pv-font-body);
    background-color: var(--pv-bg);
    color: var(--pv-text);
}

[data-testid="stMainBlockContainer"] {
    max-width: 1280px;
    padding-top: 1.5rem;
    padding-bottom: 2.5rem;
}

/* ── Sidebar Navigation ──────────────────────────────────────── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, var(--pv-primary) 0%, var(--pv-primary-container) 100%);
    border-right: 1px solid rgba(193, 201, 193, 0.25);
}
[data-testid="stSidebar"] * {
    color: var(--pv-on-primary) !important;
}
[data-testid="stSidebar"] .stRadio > div {
    gap: 0.25rem;
}
[data-testid="stSidebar"] .stRadio label {
    font-family: var(--pv-font-body);
    font-size: 0.94rem;
    font-weight: 700;
    padding: 0.5rem 0.75rem;
    border-radius: var(--pv-radius);
    transition: background-color 150ms ease-out;
}
[data-testid="stSidebar"] .stRadio label:hover {
    background-color: rgba(203, 234, 214, 0.14);
}
[data-testid="stSidebar"] hr {
    border-color: rgba(203, 234, 214, 0.25);
    margin: 0.9rem 0;
}

/* ── Native Streamlit Buttons ────────────────────────────────── */
.stButton > button {
    font-family: var(--pv-font-body);
    font-weight: 700;
    font-size: 0.92rem;
    border-radius: var(--pv-radius-md);
    min-height: 44px;
    padding: 0.6rem 1.25rem;
    transition: all 150ms ease-out;
}
.stButton > button[kind="primary"] {
    background-color: var(--pv-primary);
    color: var(--pv-on-primary);
    border: 1px solid var(--pv-primary);
    box-shadow: var(--pv-shadow-sm);
}
.stButton > button[kind="primary"]:hover {
    background-color: var(--pv-primary-container);
    border-color: var(--pv-primary-container);
}
.stButton > button[kind="secondary"] {
    background-color: var(--pv-surface-card);
    color: var(--pv-primary);
    border: 1px solid var(--pv-outline-variant);
}
.stButton > button[kind="secondary"]:hover {
    background-color: var(--pv-surface-low);
    border-color: var(--pv-primary);
}

/* ── Stitch Shared Hero & Page Header ────────────────────────── */
.pv-hero, .phyto-header {
    background: linear-gradient(135deg, var(--pv-primary) 0%, var(--pv-primary-container) 100%);
    color: var(--pv-on-primary);
    padding: 2.5rem 2.25rem;
    border-radius: var(--pv-radius-xl);
    margin-bottom: 1.75rem;
    box-shadow: var(--pv-shadow-md);
}
.phyto-header {
    text-align: center;
}
.pv-hero-badge {
    display: inline-block;
    background: rgba(203, 234, 214, 0.18);
    color: var(--pv-on-primary-container);
    border: 1px solid rgba(203, 234, 214, 0.35);
    border-radius: var(--pv-radius-pill);
    padding: 0.28rem 0.85rem;
    font-family: var(--pv-font-body);
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.4px;
    margin-bottom: 0.85rem;
}
.pv-hero-title, .phyto-header h1 {
    font-family: var(--pv-font-display);
    font-size: 3rem;
    font-weight: 700;
    line-height: 1.12;
    letter-spacing: -0.5px;
    margin: 0 0 0.65rem;
    color: var(--pv-on-primary);
}
.pv-hero-subtitle, .phyto-header p {
    font-family: var(--pv-font-body);
    font-size: 1.05rem;
    line-height: 1.6;
    color: rgba(255, 255, 255, 0.92);
    margin: 0;
    max-width: 720px;
}
.phyto-header p {
    margin: 0 auto;
}

/* ── Section Headings ────────────────────────────────────────── */
.pv-section-title, .section-title {
    font-family: var(--pv-font-display);
    color: var(--pv-primary);
    font-size: 1.85rem;
    font-weight: 600;
    line-height: 1.25;
    letter-spacing: -0.25px;
    margin: 1.75rem 0 0.35rem;
    border-left: 4px solid var(--pv-primary);
    padding-left: 0.8rem;
}
.pv-section-sub {
    font-family: var(--pv-font-body);
    color: var(--pv-text-muted);
    font-size: 0.95rem;
    margin: 0 0 1.1rem;
}

/* ── Stitch Cards ────────────────────────────────────────────── */
.pv-card, .info-card {
    background: var(--pv-surface-card);
    border-radius: var(--pv-radius-lg);
    padding: 1.35rem 1.5rem;
    border: 1px solid rgba(193, 201, 193, 0.55);
    box-shadow: var(--pv-shadow-sm);
    margin-bottom: 1rem;
    box-sizing: border-box;
    overflow-wrap: break-word;
    word-break: break-word;
}
.pv-card h3, .info-card h3 {
    font-family: var(--pv-font-body);
    color: var(--pv-primary);
    font-size: 1.08rem;
    font-weight: 700;
    margin: 0 0 0.5rem;
}
.pv-card p, .info-card p, .info-card li {
    font-family: var(--pv-font-body);
    color: var(--pv-text-muted);
    font-size: 0.93rem;
    line-height: 1.6;
    margin: 0;
}
.info-card p + p { margin-top: 0.45rem; }
.info-card ul { padding-left: 1.2rem; margin: 0.3rem 0 0; }

.pv-step-num {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 30px;
    height: 30px;
    border-radius: var(--pv-radius-pill);
    background: var(--pv-secondary-container);
    color: var(--pv-primary);
    font-family: var(--pv-font-mono);
    font-size: 0.82rem;
    font-weight: 500;
    margin-bottom: 0.65rem;
}

.pv-kpi-card {
    background: var(--pv-surface-card);
    border: 1px solid rgba(193, 201, 193, 0.55);
    border-radius: var(--pv-radius-lg);
    padding: 1.15rem 1.25rem;
    box-shadow: var(--pv-shadow-sm);
    margin-bottom: 0.85rem;
}
.pv-kpi-val {
    font-family: var(--pv-font-mono);
    font-size: 1.45rem;
    font-weight: 500;
    color: var(--pv-primary);
    line-height: 1.2;
}
.pv-kpi-lbl {
    font-family: var(--pv-font-body);
    font-size: 0.82rem;
    color: var(--pv-text-muted);
    margin-top: 0.25rem;
}

/* ── Stitch Badges ───────────────────────────────────────────── */
.pv-badge-status, .species-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    background: var(--pv-secondary-container);
    color: var(--pv-on-secondary-container);
    border-radius: var(--pv-radius-pill);
    padding: 0.32rem 0.85rem;
    font-family: var(--pv-font-body);
    font-size: 0.82rem;
    font-weight: 700;
    margin: 0.25rem 0.35rem 0.25rem 0;
}
.pv-badge-numeric {
    display: inline-flex;
    align-items: center;
    background: var(--pv-primary);
    color: var(--pv-on-primary);
    border-radius: var(--pv-radius-pill);
    padding: 0.2rem 0.65rem;
    font-family: var(--pv-font-mono);
    font-size: 0.8rem;
    font-weight: 500;
}
.pv-badge-warning {
    display: inline-flex;
    align-items: center;
    background: var(--pv-warning-bg);
    color: var(--pv-warning-text);
    border-radius: var(--pv-radius-pill);
    padding: 0.22rem 0.7rem;
    font-family: var(--pv-font-body);
    font-size: 0.78rem;
    font-weight: 700;
}

/* ── Stitch Alerts ───────────────────────────────────────────── */
.pv-alert {
    display: flex;
    align-items: flex-start;
    gap: 0.75rem;
    padding: 0.95rem 1.15rem;
    border-radius: var(--pv-radius-md);
    font-family: var(--pv-font-body);
    font-size: 0.9rem;
    line-height: 1.55;
    margin: 1rem 0;
}
.pv-alert-info {
    background: rgba(209, 229, 213, 0.65);
    color: var(--pv-on-secondary-container);
    border: 1px solid rgba(193, 201, 193, 0.7);
}
.pv-alert-warning, .disclaimer {
    background: var(--pv-warning-bg);
    color: var(--pv-warning-text);
    border: 1px solid rgba(180, 83, 9, 0.28);
}

/* ── Footers ─────────────────────────────────────────────────── */
.pv-app-footer {
    margin-top: 2.25rem;
    padding-top: 1.15rem;
    border-top: 1px solid var(--pv-outline-variant);
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 0.75rem;
    font-size: 0.82rem;
    color: var(--pv-text-muted);
}
.pv-mono {
    font-family: var(--pv-font-mono);
    font-size: 0.8rem;
}
.phyto-footer {
    font-size: 0.75rem;
    opacity: 0.85;
    margin-top: 1.2rem;
    padding-top: 0.75rem;
    border-top: 1px solid rgba(203, 234, 214, 0.25);
    text-align: center;
}

/* ── Legacy Identify / Plant Info Classes (Tokenized) ────────── */
.info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem 1rem; margin-top: 0.4rem; }
.info-item { display: flex; flex-direction: column; gap: 2px; }
.info-label { font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.5px; color: var(--pv-text-muted); font-weight: 700; }
.info-value { font-size: 0.9rem; color: var(--pv-text); }
.metric-pill { background: var(--pv-surface-card); border: 1px solid rgba(193,201,193,0.55); border-radius: var(--pv-radius-lg); padding: 1rem; margin-bottom: 0.75rem; box-shadow: var(--pv-shadow-sm); text-align: center; }
.metric-value { font-family: var(--pv-font-mono); font-size: 1.45rem; font-weight: 500; color: var(--pv-primary); }
.metric-label { font-size: 0.82rem; color: var(--pv-text-muted); }
.guidance-panel { background: var(--pv-surface-low); border: 1px solid var(--pv-outline-variant); border-radius: var(--pv-radius-lg); padding: 1rem 1.25rem; margin-bottom: 1.25rem; }
.guidance-title { font-weight: 700; color: var(--pv-primary); margin-bottom: 0.55rem; }
.guidance-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0.55rem 1rem; font-size: 0.88rem; color: var(--pv-text-muted); }
.ood-banner { border-radius: var(--pv-radius-md); padding: 0.95rem 1.15rem; margin-bottom: 1rem; }
.ood-ok { background: var(--pv-secondary-container); color: var(--pv-on-secondary-container); border: 1px solid var(--pv-outline-variant); }
.ood-mid, .ood-high { background: var(--pv-warning-bg); color: var(--pv-warning-text); border: 1px solid rgba(180,83,9,0.35); }
.ood-banner-title { font-size: 0.95rem; margin-bottom: 0.25rem; }
.ood-banner-body { font-size: 0.88rem; line-height: 1.5; }
.ood-meta { font-family: var(--pv-font-mono); font-size: 0.76rem; margin-top: 0.4rem; opacity: 0.9; }
.prediction-card { background: var(--pv-surface-card); border: 1px solid rgba(193,201,193,0.65); border-radius: var(--pv-radius-lg); padding: 1.25rem; box-shadow: var(--pv-shadow-sm); }
.result-row { display: flex; justify-content: space-between; align-items: center; gap: 1rem; flex-wrap: wrap; }
.plant-name { font-family: var(--pv-font-display); font-size: 1.65rem; font-weight: 700; color: var(--pv-primary); }
.plant-part { font-size: 0.84rem; color: var(--pv-text-muted); }
.confidence { display: inline-block; color: #fff; padding: 0.35rem 0.85rem; border-radius: var(--pv-radius-pill); font-family: var(--pv-font-mono); font-size: 0.85rem; }
.subsection-label { font-weight: 700; color: var(--pv-primary); font-size: 1rem; margin-bottom: 0.25rem; }
.score-row { display: flex; align-items: center; gap: 0.6rem; margin-bottom: 0.55rem; }
.score-label { min-width: 115px; font-size: 0.86rem; font-weight: 700; color: var(--pv-text); }
.score-bar-bg { flex: 1; height: 10px; background: var(--pv-surface-mid); border-radius: var(--pv-radius-pill); overflow: hidden; }
.score-bar-fill { height: 100%; border-radius: var(--pv-radius-pill); }
.score-pct { min-width: 52px; text-align: right; font-family: var(--pv-font-mono); font-size: 0.82rem; color: var(--pv-text-muted); }
.disclaimer { border-radius: var(--pv-radius-md); padding: 0.85rem 1.1rem; font-size: 0.86rem; margin-top: 1rem; }
.caution-note, .ood-info-warn {
    background: var(--pv-warning-bg);
    color: var(--pv-warning-text);
    border: 1px solid rgba(180, 83, 9, 0.30);
    border-radius: var(--pv-radius-md);
    padding: 0.85rem 1.1rem;
    font-size: 0.88rem;
    line-height: 1.55;
    margin: 0.75rem 0;
}
.ood-info-caution {
    background: rgba(209, 229, 213, 0.65);
    color: var(--pv-on-secondary-container);
    border: 1px solid rgba(193, 201, 193, 0.75);
    border-radius: var(--pv-radius-md);
    padding: 0.85rem 1.1rem;
    font-size: 0.88rem;
    line-height: 1.55;
    margin: 0.75rem 0;
}

/* ── Stitch File Uploader Dropzone & Image Frame ─────────────── */
[data-testid="stFileUploaderDropzone"] {
    background-color: var(--pv-surface-card);
    border: 2px dashed var(--pv-outline-variant);
    border-radius: var(--pv-radius-xl);
    padding: 1.75rem 1.5rem;
    transition: border-color 150ms ease-out, background-color 150ms ease-out;
}
[data-testid="stFileUploaderDropzone"]:hover {
    border-color: var(--pv-primary);
    background-color: var(--pv-surface-low);
}
[data-testid="stFileUploaderDropzone"] button {
    background-color: var(--pv-primary) !important;
    color: var(--pv-on-primary) !important;
    border-radius: var(--pv-radius-md) !important;
    font-weight: 700 !important;
    border: none !important;
}
[data-testid="stImage"] img {
    border-radius: var(--pv-radius-lg);
    border: 1px solid rgba(193, 201, 193, 0.6);
    box-shadow: var(--pv-shadow-sm);
}

/* ── Stitch Search Input & Directory Cards ───────────────────── */
[data-testid="stTextInput"] input {
    background-color: var(--pv-surface-card);
    border: 1px solid var(--pv-outline-variant);
    border-radius: var(--pv-radius-md);
    color: var(--pv-text);
    font-family: var(--pv-font-body);
    padding: 0.55rem 0.85rem;
}
[data-testid="stTextInput"] input:focus {
    border-color: var(--pv-primary);
    box-shadow: 0 0 0 2px rgba(8, 56, 35, 0.16);
}
.pv-dir-card {
    background: var(--pv-surface-card);
    border: 1px solid rgba(193, 201, 193, 0.6);
    border-radius: var(--pv-radius-lg);
    padding: 1.05rem 1.15rem;
    box-shadow: var(--pv-shadow-sm);
    margin-bottom: 0.5rem;
}
.pv-dir-title {
    font-family: var(--pv-font-display);
    font-size: 1.3rem;
    font-weight: 700;
    color: var(--pv-primary);
    margin: 0 0 0.15rem;
}
.pv-dir-sci {
    font-family: var(--pv-font-mono);
    font-size: 0.76rem;
    color: var(--pv-secondary);
    font-style: italic;
    margin: 0 0 0.45rem;
}
.pv-dir-meta {
    font-size: 0.82rem;
    color: var(--pv-text-muted);
    margin: 0;
}

/* ── Responsive Breakpoints (Mobile <= 768px) ─────────────────── */
@media (max-width: 768px) {
    [data-testid="stMainBlockContainer"] {
        padding-top: 1rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }
    .pv-hero, .phyto-header {
        padding: 1.5rem 1.25rem;
        border-radius: var(--pv-radius-lg);
    }
    .pv-hero-title, .phyto-header h1 {
        font-size: 2rem;
        line-height: 1.18;
        letter-spacing: -0.25px;
    }
    .pv-section-title, .section-title {
        font-size: 1.45rem;
    }
    .pv-card, .info-card {
        padding: 1.1rem 1.15rem;
    }
    .guidance-grid, .info-grid {
        grid-template-columns: 1fr;
    }
    .stButton > button {
        width: 100%;
    }
}
</style>
        """,
        unsafe_allow_html=True,
    )
