"""
PhytoVision — Global Design System CSS (aligned with Figma PhytoVision UI Redesign)
"""

import streamlit as st


def inject_css() -> None:
    st.markdown(
        """
<style>
/* ── Google Fonts ────────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@600;700&family=Playfair+Display:wght@600;700&display=swap');

/* ── Figma Design Tokens ─────────────────────────────────────── */
:root {
    --pv-bg-canvas:     #F7FAF7;
    --pv-bg-surface:    #FFFFFF;
    --pv-bg-tint:       #EAF4ED;
    --pv-bg-tint-muted: #F1F7F3;
    --pv-green-dark:    #14452B;
    --pv-green-fresh:   #2E7D4F;
    --pv-green-accent:  #8AC09C;
    --pv-border:        #DCE8DF;
    --pv-text-primary:  #16261C;
    --pv-text-secondary:#4D6656;
    --pv-text-on-brand: #FFFFFF;
    --pv-success:       #1E6B3A;
    --pv-success-bg:    #EDF7F0;
    --pv-warning:       #B45309;
    --pv-warning-bg:    #FEF6EC;
    --pv-alert:         #B91C1C;
    --pv-alert-bg:      #FEF2F2;
    --pv-radius-sm:     8px;
    --pv-radius-md:     12px;
    --pv-radius-lg:     14px;
    --pv-radius-pill:   999px;
    --pv-shadow-card:   0 2px 10px rgba(20, 69, 43, 0.06);
    --pv-shadow-float:  0 12px 32px rgba(20, 69, 43, 0.16);

    /* Legacy token aliases preserved for compatibility */
    --green-dark:   var(--pv-green-dark);
    --green-mid:    var(--pv-green-fresh);
    --green-light:  var(--pv-green-fresh);
    --green-pale:   var(--pv-bg-tint);
    --green-accent: var(--pv-green-accent);
    --text-primary: var(--pv-text-primary);
    --text-secondary: var(--pv-text-secondary);
    --white:        var(--pv-bg-surface);
    --card-shadow:  var(--pv-shadow-card);
    --radius:       var(--pv-radius-lg);
    --orange-warn:  var(--pv-warning);
}

/* ── App shell ───────────────────────────────────────────────── */
html, body, [data-testid="stAppViewContainer"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    background-color: var(--pv-bg-canvas);
    color: var(--pv-text-primary);
}

[data-testid="stMainBlockContainer"] {
    padding-left: 3.75rem;
    padding-right: 2rem;
    padding-bottom: 5.5rem;
}

/* ── Hide conventional vertical sidebar (replaced by Left-Edge Radial Nav) ─ */
[data-testid="stSidebar"],
[data-testid="collapsedControl"],
[data-testid="stSidebarCollapsedControl"] {
    display: none !important;
    visibility: hidden !important;
    width: 0 !important;
}

/* ── Header / Hero Banner ────────────────────────────────────── */
.phyto-header,
.pv-hero {
    background-color: var(--pv-green-dark);
    color: var(--pv-text-on-brand);
    padding: 2rem 2rem 1.85rem;
    border-radius: var(--pv-radius-lg);
    margin-bottom: 1.5rem;
    border: 1px solid rgba(138, 192, 156, 0.25);
    box-shadow: var(--pv-shadow-card);
}
.phyto-header { text-align: center; }
.pv-hero-light {
    background-color: var(--pv-bg-surface);
    color: var(--pv-text-primary);
    border: 1px solid var(--pv-border);
    padding: 1.75rem 2rem;
    border-radius: var(--pv-radius-lg);
    margin-bottom: 1.25rem;
    box-shadow: var(--pv-shadow-card);
}
.pv-eyebrow {
    font-family: 'Inter', sans-serif;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--pv-green-fresh);
    margin-bottom: 0.35rem;
}
.phyto-header h1,
.pv-hero h1 {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 2.2rem;
    font-weight: 700;
    margin: 0 0 0.35rem;
    letter-spacing: 0.01em;
    color: var(--pv-text-on-brand);
}
.pv-hero-light h1 {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 2.1rem;
    font-weight: 700;
    margin: 0 0 0.45rem;
    color: var(--pv-green-dark);
    line-height: 1.2;
}
.phyto-header p,
.pv-hero p {
    font-size: 0.98rem;
    opacity: 0.92;
    margin: 0;
    line-height: 1.55;
}
.pv-hero-light p {
    color: var(--pv-text-secondary);
    font-size: 0.96rem;
    margin: 0;
    line-height: 1.6;
}

/* ── Section heading ─────────────────────────────────────────── */
.section-title {
    font-family: 'Playfair Display', Georgia, serif;
    color: var(--pv-green-dark);
    font-size: 1.42rem;
    font-weight: 600;
    border-left: 4px solid var(--pv-green-fresh);
    padding-left: 0.75rem;
    margin: 1.5rem 0 0.9rem;
}

/* ── Elevated Card Surface ───────────────────────────────────── */
.info-card,
.pv-card {
    background: var(--pv-bg-surface);
    border-radius: var(--pv-radius-lg);
    padding: 1.15rem 1.35rem;
    box-shadow: var(--pv-shadow-card);
    border: 1px solid var(--pv-border);
    border-left: 4px solid var(--pv-green-fresh);
    margin-bottom: 0.9rem;
    overflow-wrap: break-word;
    word-break: break-word;
    box-sizing: border-box;
}
.pv-card {
    border-left: 1px solid var(--pv-border);
}
.info-card h3, .info-card h4,
.pv-card h3, .pv-card h4 {
    color: var(--pv-green-dark);
    margin: 0 0 0.5rem;
    font-size: 1.02rem;
    font-weight: 600;
}
.info-card p, .info-card li,
.pv-card p, .pv-card li {
    color: var(--pv-text-primary);
    font-size: 0.91rem;
    line-height: 1.6;
    margin: 0;
    overflow-wrap: break-word;
    word-break: break-word;
}
.info-card p + p, .pv-card p + p { margin-top: 0.45rem; }
.info-card ul, .pv-card ul {
    padding-left: 1.2rem;
    margin: 0.3rem 0 0;
}

/* ── Info Grid ───────────────────────────────────────────────── */
.info-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0.65rem 1.25rem;
    margin-top: 0.4rem;
}
.info-item {
    display: flex;
    flex-direction: column;
    gap: 2px;
}
.info-label {
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--pv-text-secondary);
    font-weight: 600;
}
.info-value {
    font-size: 0.92rem;
    color: var(--pv-text-primary);
    overflow-wrap: break-word;
    word-break: break-word;
}

/* ── Badges & Metric Pills ───────────────────────────────────── */
.species-badge,
.pv-pill {
    display: inline-block;
    background: var(--pv-bg-tint);
    color: var(--pv-green-dark);
    border: 1px solid var(--pv-green-accent);
    border-radius: var(--pv-radius-pill);
    padding: 4px 12px;
    font-size: 0.82rem;
    font-weight: 600;
    margin: 3px 4px 3px 0;
}
.pv-badge-na {
    background: var(--pv-bg-tint-muted);
    color: var(--pv-text-secondary);
    border-color: var(--pv-border);
}
.pv-badge-warn {
    background: var(--pv-warning-bg);
    color: var(--pv-warning);
    border-color: #F6C892;
}
.metric-pill,
.pv-stat-card {
    background: var(--pv-bg-surface);
    border: 1px solid var(--pv-border);
    border-radius: var(--pv-radius-lg);
    padding: 0.95rem 1.1rem;
    box-shadow: var(--pv-shadow-card);
    margin-bottom: 0.65rem;
}
.metric-pill .metric-value,
.pv-stat-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.45rem;
    font-weight: 700;
    color: var(--pv-green-dark);
    font-variant-numeric: tabular-nums;
}
.metric-pill .metric-label,
.pv-stat-label {
    font-size: 0.78rem;
    color: var(--pv-text-secondary);
    margin-top: 3px;
}

/* ── Part & Variety Image Placeholders ───────────────────────── */
.pv-part-placeholder {
    background: var(--pv-bg-tint-muted);
    border: 1.5px dashed var(--pv-green-accent);
    border-radius: var(--pv-radius-md);
    padding: 1.55rem 1rem;
    text-align: center;
    color: var(--pv-text-secondary);
    margin-bottom: 0.65rem;
    min-height: 150px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    gap: 0.3rem;
}
.pv-part-placeholder strong {
    color: var(--pv-green-dark);
    font-size: 0.86rem;
}
.pv-part-placeholder span {
    font-size: 0.76rem;
    line-height: 1.4;
}

/* ── Rounded Image Frames ────────────────────────────────────── */
div[data-testid="stImage"] img {
    border-radius: var(--pv-radius-md);
    border: 1px solid var(--pv-border);
}

/* ── Upload zone ─────────────────────────────────────────────── */
.upload-zone {
    background: var(--pv-bg-surface);
    border: 2px dashed var(--pv-green-accent);
    border-radius: var(--pv-radius-lg);
    padding: 1.4rem;
    text-align: center;
    margin-bottom: 1rem;
}

/* ── Prediction result card ──────────────────────────────────── */
.prediction-card {
    background: var(--pv-bg-surface);
    border-radius: var(--pv-radius-lg);
    padding: 1.35rem 1.5rem;
    box-shadow: var(--pv-shadow-card);
    border: 1px solid var(--pv-green-accent);
    border-left: 5px solid var(--pv-green-dark);
    margin: 0.75rem 0 1rem;
    box-sizing: border-box;
}
.result-row {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 0.8rem;
    flex-wrap: wrap;
}
.prediction-card .plant-name {
    font-family: 'Playfair Display', Georgia, serif;
    color: var(--pv-green-dark);
    font-size: 1.65rem;
    font-weight: 700;
    margin: 0 0 0.2rem;
    word-break: break-word;
}
.prediction-card .plant-part {
    font-size: 0.92rem;
    color: var(--pv-text-secondary);
    margin: 0;
}
.prediction-card .confidence {
    display: inline-block;
    color: white;
    border-radius: var(--pv-radius-pill);
    padding: 4px 14px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.84rem;
    font-weight: 700;
    white-space: nowrap;
    margin-top: 4px;
}

/* ── Top-3 score bar ─────────────────────────────────────────── */
.subsection-label {
    font-weight: 600;
    color: var(--pv-green-dark);
    font-size: 0.88rem;
    margin: 0.6rem 0 0.5rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
.score-row {
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 7px 0;
    font-size: 0.85rem;
    color: var(--pv-text-primary);
    flex-wrap: nowrap;
}
.score-label {
    min-width: 110px;
    max-width: 130px;
    font-weight: 500;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    flex-shrink: 0;
}
.score-part { font-weight: 400; color: var(--pv-text-secondary); }
.score-bar-bg {
    flex: 1;
    background: var(--pv-bg-tint);
    border-radius: var(--pv-radius-pill);
    height: 10px;
    overflow: hidden;
    min-width: 40px;
}
.score-bar-fill {
    height: 100%;
    border-radius: var(--pv-radius-pill);
    transition: width 0.25s ease;
}
.score-pct {
    min-width: 48px;
    text-align: right;
    font-family: 'JetBrains Mono', monospace;
    font-weight: 600;
    color: var(--pv-green-dark);
    flex-shrink: 0;
}

/* ── Callouts & OOD / uncertainty banners ────────────────────── */
.disclaimer,
.ood-info-caution {
    background: var(--pv-warning-bg);
    border-left: 4px solid var(--pv-warning);
    border-radius: var(--pv-radius-sm);
    padding: 0.85rem 1rem;
    font-size: 0.86rem;
    color: #5C340A;
    margin: 0.75rem 0;
    overflow-wrap: break-word;
}
.evidence-note {
    background: var(--pv-bg-tint);
    border-left: 4px solid var(--pv-green-fresh);
    border-radius: var(--pv-radius-sm);
    padding: 0.85rem 1rem;
    font-size: 0.86rem;
    color: var(--pv-green-dark);
    margin: 0.75rem 0;
}
.ood-banner {
    border-radius: var(--pv-radius-md);
    padding: 1rem 1.2rem;
    margin: 0.8rem 0 1rem;
    box-sizing: border-box;
}
.ood-banner-title { font-size: 0.95rem; margin-bottom: 0.35rem; }
.ood-banner-body { font-size: 0.87rem; line-height: 1.55; margin-bottom: 0.35rem; }
.ood-meta { font-size: 0.78rem; opacity: 0.8; font-style: italic; }
.ood-ok {
    background: var(--pv-success-bg);
    border-left: 4px solid var(--pv-success);
    color: var(--pv-green-dark);
}
.ood-mid {
    background: var(--pv-warning-bg);
    border-left: 4px solid var(--pv-warning);
    color: #5C340A;
}
.ood-high,
.ood-info-warn {
    background: var(--pv-alert-bg);
    border-left: 4px solid var(--pv-alert);
    border-radius: var(--pv-radius-sm);
    padding: 0.85rem 1rem;
    font-size: 0.86rem;
    color: #7F1D1D;
    margin: 0.65rem 0 0.9rem;
    overflow-wrap: break-word;
}

/* ── Guidance panel ──────────────────────────────────────────── */
.guidance-panel {
    background: var(--pv-bg-surface);
    border: 1px solid var(--pv-border);
    border-radius: var(--pv-radius-lg);
    padding: 1rem 1.3rem;
    margin-bottom: 1rem;
    box-shadow: var(--pv-shadow-card);
}
.guidance-title {
    font-weight: 700;
    color: var(--pv-green-dark);
    font-size: 0.95rem;
    margin-bottom: 0.6rem;
}
.guidance-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0.5rem 1.2rem;
}
.guidance-item {
    display: flex;
    align-items: flex-start;
    gap: 0.5rem;
    font-size: 0.85rem;
    color: var(--pv-text-primary);
    line-height: 1.5;
}
.guidance-icon { flex-shrink: 0; font-size: 1rem; }

/* ── Global Button Contrast Fix (Primary & Secondary across OS themes) ─ */
.stButton > button,
.stFormSubmitButton > button {
    background-color: var(--pv-green-dark);
    color: var(--pv-text-on-brand) !important;
    border: 1px solid var(--pv-green-dark);
    border-radius: var(--pv-radius-sm);
    padding: 0.48rem 1rem;
    font-weight: 600;
    font-size: 0.9rem;
    transition: background-color 0.15s ease, border-color 0.15s ease;
}
.stButton > button p,
.stFormSubmitButton > button p {
    color: inherit !important;
}
.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background-color: var(--pv-green-fresh);
    border-color: var(--pv-green-fresh);
}
.stButton > button[kind="secondary"],
.stButton > button[data-testid="stBaseButton-secondary"] {
    background-color: var(--pv-bg-tint) !important;
    color: var(--pv-green-dark) !important;
    border: 1px solid var(--pv-green-accent) !important;
}
.stButton > button[kind="secondary"]:hover,
.stButton > button[data-testid="stBaseButton-secondary"]:hover {
    background-color: #DCEEE1 !important;
    border-color: var(--pv-green-fresh) !important;
}

div[data-testid="stMetricValue"] {
    color: var(--pv-green-dark) !important;
    font-family: 'JetBrains Mono', monospace;
    font-weight: 700;
}

/* ── Footer ──────────────────────────────────────────────────── */
.phyto-footer {
    text-align: center;
    color: var(--pv-text-secondary);
    font-size: 0.78rem;
    margin-top: 2rem;
    padding-top: 0.9rem;
    border-top: 1px solid rgba(255, 255, 255, 0.16);
}

/* ═══════════════════════════════════════════════════════════════
   ISOLATED FLOATING BOTANICAL CHATBOT (.st-key-pv_chatbot / _fab)
   All rules are strictly scoped so other pages remain unaffected.
   ═══════════════════════════════════════════════════════════════ */
.st-key-pv_chatbot_fab {
    position: fixed !important;
    bottom: 20px !important;
    right: 24px !important;
    width: auto !important;
    min-width: 220px;
    max-width: 270px;
    z-index: 999990 !important;
    background: transparent !important;
}
.st-key-pv_chatbot_fab button {
    background-color: var(--pv-green-dark) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(255, 255, 255, 0.22) !important;
    border-radius: var(--pv-radius-pill) !important;
    box-shadow: var(--pv-shadow-float) !important;
    padding: 0.65rem 1.25rem !important;
    width: 100% !important;
    white-space: nowrap !important;
}
.st-key-pv_chatbot_fab button * {
    color: #FFFFFF !important;
}
.st-key-pv_chatbot_fab button:hover {
    background-color: var(--pv-green-fresh) !important;
}

.st-key-pv_chatbot {
    position: fixed !important;
    bottom: 18px !important;
    right: 22px !important;
    width: 396px !important;
    max-width: calc(100vw - 24px) !important;
    max-height: 82vh !important;
    z-index: 999995 !important;
    background-color: #FFFFFF !important;
    color: #16261C !important;
    color-scheme: light !important;
    border: 1.5px solid #8AC09C !important;
    border-radius: 14px !important;
    box-shadow: 0 12px 32px rgba(20, 69, 43, 0.18) !important;
    padding: 0.65rem 0.75rem 0.7rem !important;
    overflow: hidden !important;
}
.st-key-pv_chatbot > [data-testid="stVerticalBlock"],
.st-key-pv_chatbot [data-testid="stVerticalBlock"] {
    gap: 0.45rem !important;
}

/* Header strip & Minimize / Close icon buttons */
.st-key-pv_chatbot_header [data-testid="stHorizontalBlock"] {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    align-items: center !important;
    gap: 8px !important;
    background-color: #14452B !important;
    border-radius: 10px !important;
    padding: 0.6rem 0.7rem !important;
    min-height: 54px !important;
}
.st-key-pv_chatbot_header [data-testid="stHorizontalBlock"] > div:first-child {
    flex: 1 1 auto !important;
    min-width: 0 !important;
}
.st-key-pv_chatbot_header [data-testid="stHorizontalBlock"] > div:nth-child(2),
.st-key-pv_chatbot_header [data-testid="stHorizontalBlock"] > div:nth-child(3) {
    flex: 0 0 34px !important;
    width: 34px !important;
    min-width: 34px !important;
}
.pv-chatbot-header-box {
    color: #FFFFFF !important;
    line-height: 1.25;
}
.pv-chatbot-header-box .pv-chatbot-title {
    color: #FFFFFF !important;
    font-weight: 700;
    font-size: 0.92rem;
    margin: 0;
}
.pv-chatbot-header-box .pv-chatbot-sub {
    color: #EAF4ED !important;
    font-size: 0.72rem;
    opacity: 0.92;
    margin: 1px 0 0;
}
.st-key-pv_chatbot_header button {
    background-color: rgba(255, 255, 255, 0.16) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(255, 255, 255, 0.35) !important;
    border-radius: 8px !important;
    width: 32px !important;
    min-width: 32px !important;
    height: 32px !important;
    min-height: 32px !important;
    padding: 0 !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    font-size: 1rem !important;
    font-weight: 700 !important;
    line-height: 1 !important;
}
.st-key-pv_chatbot_header button * {
    color: #FFFFFF !important;
    margin: 0 !important;
    line-height: 1 !important;
    font-size: 0.95rem !important;
}
.st-key-pv_chatbot_header button:hover {
    background-color: #2E7D4F !important;
    border-color: #FFFFFF !important;
}

/* Context chip + Reset row */
.st-key-pv_chatbot_context [data-testid="stHorizontalBlock"] {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    align-items: center !important;
    gap: 8px !important;
    width: 100% !important;
}
.st-key-pv_chatbot_context [data-testid="stHorizontalBlock"] > div:first-child {
    flex: 1 1 0% !important;
    min-width: 0 !important;
    width: 100% !important;
}
.st-key-pv_chatbot_context [data-testid="stHorizontalBlock"] > div:last-child {
    flex: 0 0 72px !important;
    width: 72px !important;
    min-width: 72px !important;
}
.pv-chatbot-ctx {
    display: block !important;
    width: 100% !important;
    box-sizing: border-box !important;
    background-color: #EAF4ED !important;
    color: #14452B !important;
    border: 1px solid #8AC09C !important;
    border-radius: 999px;
    padding: 4px 12px;
    font-size: 0.75rem;
    font-weight: 600;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}
.st-key-pv_chatbot_context button {
    background-color: #F1F7F3 !important;
    color: #14452B !important;
    border: 1px solid #8AC09C !important;
    border-radius: 8px !important;
    padding: 0.22rem 0.65rem !important;
    min-height: 28px !important;
    font-size: 0.76rem !important;
    font-weight: 600 !important;
    white-space: nowrap !important;
}
.st-key-pv_chatbot_context button * {
    color: #14452B !important;
}
.st-key-pv_chatbot_context button:hover {
    background-color: #EAF4ED !important;
}

/* Scrollable message history — high-contrast dark green / charcoal text */
.st-key-pv_chatbot_messages {
    background-color: #F7FAF7 !important;
    border: 1px solid #DCE8DF !important;
    border-radius: 10px !important;
    padding: 0.45rem 0.55rem !important;
}
.st-key-pv_chatbot_messages [data-testid="stChatMessage"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DCE8DF !important;
    border-left: 3px solid #2E7D4F !important;
    border-radius: 10px !important;
    padding: 0.55rem 0.7rem !important;
    margin-bottom: 0.35rem !important;
    color: #16261C !important;
    gap: 0.55rem !important;
}
.st-key-pv_chatbot_messages [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    background-color: #EAF4ED !important;
    border: 1px solid #8AC09C !important;
    border-left: 3px solid #14452B !important;
}
.st-key-pv_chatbot_messages [data-testid="stChatMessage"] p,
.st-key-pv_chatbot_messages [data-testid="stChatMessage"] li,
.st-key-pv_chatbot_messages [data-testid="stChatMessage"] span,
.st-key-pv_chatbot_messages [data-testid="stChatMessage"] strong,
.st-key-pv_chatbot_messages [data-testid="stChatMessage"] em,
.st-key-pv_chatbot_messages [data-testid="stChatMessage"] h1,
.st-key-pv_chatbot_messages [data-testid="stChatMessage"] h2,
.st-key-pv_chatbot_messages [data-testid="stChatMessage"] h3,
.st-key-pv_chatbot_messages [data-testid="stChatMessage"] h4,
.st-key-pv_chatbot_messages [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
    color: #16261C !important;
    opacity: 1 !important;
    font-size: 0.85rem !important;
    line-height: 1.5 !important;
}
.st-key-pv_chatbot_messages [data-testid="stChatMessage"] a {
    color: #14452B !important;
    font-weight: 600 !important;
    text-decoration: underline !important;
}
.st-key-pv_chatbot_messages [data-testid="stChatMessage"] code {
    background-color: #E3EFE6 !important;
    color: #14452B !important;
    border: 1px solid #C5DBC9 !important;
    border-radius: 4px !important;
    padding: 1px 5px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.78rem !important;
}
.st-key-pv_chatbot_messages [data-testid="stChatMessage"] pre {
    background-color: #EEF5F0 !important;
    border: 1px solid #C5DBC9 !important;
    border-radius: 8px !important;
    padding: 0.55rem 0.7rem !important;
    overflow-x: auto !important;
}
.st-key-pv_chatbot_messages [data-testid="stChatMessage"] pre code {
    background: transparent !important;
    border: none !important;
    padding: 0 !important;
    color: #14452B !important;
}

/* Fixed-bottom responsive input + Send row */
.st-key-pv_chatbot_input_bar [data-testid="stForm"] {
    border: none !important;
    padding: 0 !important;
    margin: 0 !important;
    background: transparent !important;
}
.st-key-pv_chatbot_input_bar [data-testid="stHorizontalBlock"] {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    align-items: center !important;
    gap: 8px !important;
}
.st-key-pv_chatbot_input_bar [data-testid="stHorizontalBlock"] > div:first-child {
    flex: 1 1 auto !important;
    min-width: 0 !important;
    width: auto !important;
}
.st-key-pv_chatbot_input_bar [data-testid="stHorizontalBlock"] > div:last-child {
    flex: 0 0 82px !important;
    width: 82px !important;
    min-width: 82px !important;
}
.st-key-pv_chatbot_input_bar [data-baseweb="input"],
.st-key-pv_chatbot_input_bar [data-baseweb="input"] > div,
.st-key-pv_chatbot_input_bar [data-baseweb="base-input"],
.st-key-pv_chatbot_input_bar [data-baseweb="base-input"] > div {
    background-color: #F7FAF7 !important;
    border-color: #8AC09C !important;
    border-radius: 8px !important;
    min-height: 38px !important;
}
.st-key-pv_chatbot_input_bar [data-baseweb="input"] {
    border: 1.5px solid #8AC09C !important;
}
.st-key-pv_chatbot_input_bar input {
    color: #16261C !important;
    background-color: #F7FAF7 !important;
    -webkit-text-fill-color: #16261C !important;
    caret-color: #14452B !important;
    font-size: 0.86rem !important;
    padding: 0.4rem 0.65rem !important;
}
.st-key-pv_chatbot_input_bar input::placeholder {
    color: #4D6656 !important;
    -webkit-text-fill-color: #4D6656 !important;
    opacity: 1 !important;
}
.st-key-pv_chatbot_input_bar .stFormSubmitButton > button {
    background-color: #14452B !important;
    color: #FFFFFF !important;
    border: 1px solid #14452B !important;
    border-radius: 8px !important;
    min-height: 38px !important;
    height: 38px !important;
    padding: 0 0.75rem !important;
    width: 100% !important;
    white-space: nowrap !important;
    font-weight: 600 !important;
    font-size: 0.86rem !important;
}
.st-key-pv_chatbot_input_bar .stFormSubmitButton > button * {
    color: #FFFFFF !important;
    white-space: nowrap !important;
    margin: 0 !important;
}
.st-key-pv_chatbot_input_bar .stFormSubmitButton > button:hover {
    background-color: #2E7D4F !important;
    border-color: #2E7D4F !important;
}

/* ═══════════════════════════════════════════════════════════════
   LEFT-EDGE SEMICIRCULAR RADIAL NAVIGATION (.st-key-pv_radial_nav)
   Anchored at left viewport boundary around vertical midpoint.
   Completely isolated from right-side chatbot and page widgets.
   ═══════════════════════════════════════════════════════════════ */
.st-key-pv_radial_nav {
    position: fixed !important;
    left: 0 !important;
    top: calc(50vh - 210px) !important;
    width: 245px !important;
    height: 420px !important;
    z-index: 999980 !important;
    background: transparent !important;
    border: none !important;
    padding: 0 !important;
    margin: 0 !important;
    pointer-events: none !important;
    overflow: visible !important;
}
.st-key-pv_radial_nav > [data-testid="stVerticalBlock"] {
    position: relative !important;
    width: 245px !important;
    height: 420px !important;
    gap: 0 !important;
    pointer-events: none !important;
}
.st-key-pv_radial_nav [data-testid="stMarkdown"] {
    position: absolute !important;
    inset: 0 !important;
    margin: 0 !important;
    pointer-events: none !important;
}

/* Semicircular trigger anchored at left viewport edge (0, 210) */
.pv-radial-trigger {
    position: absolute !important;
    left: 0 !important;
    top: 210px !important;
    transform: translateY(-50%) !important;
    width: 42px !important;
    height: 82px !important;
    border-radius: 0 42px 42px 0 !important;
    background-color: #14452B !important;
    color: #FFFFFF !important;
    border: 1.5px solid rgba(138, 192, 156, 0.55) !important;
    border-left: none !important;
    box-shadow: 0 6px 20px rgba(20, 69, 43, 0.24) !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    cursor: pointer !important;
    pointer-events: auto !important;
    z-index: 999986 !important;
    transition: background-color 0.2s ease, width 0.2s ease, box-shadow 0.2s ease !important;
}
.pv-radial-trigger:hover,
.pv-radial-trigger:focus-visible {
    background-color: #2E7D4F !important;
    width: 48px !important;
    box-shadow: 0 0 0 4px rgba(46, 125, 79, 0.22), 0 8px 24px rgba(20, 69, 43, 0.28) !important;
    outline: none !important;
}
.pv-trigger-icon {
    position: absolute;
    transition: opacity 0.2s ease, transform 0.25s cubic-bezier(0.22, 1, 0.36, 1);
}
.pv-icon-open { opacity: 1; transform: scale(1) rotate(0deg); }
.pv-icon-close { opacity: 0; transform: scale(0.5) rotate(-90deg); }
.st-key-pv_radial_nav.pv-radial-open .pv-icon-open { opacity: 0; transform: scale(0.5) rotate(90deg); }
.st-key-pv_radial_nav.pv-radial-open .pv-icon-close { opacity: 1; transform: scale(1) rotate(0deg); }

/* Semicircular 5-slice SVG fan expanding rightward from left edge */
.pv-radial-fan-svg {
    position: absolute !important;
    left: 0 !important;
    top: 0 !important;
    width: 214px !important;
    height: 420px !important;
    transform-origin: 0px 210px !important;
    transform: scale(0.18) !important;
    opacity: 0 !important;
    pointer-events: none !important;
    filter: drop-shadow(0 10px 26px rgba(20, 69, 43, 0.16)) !important;
    transition: transform 260ms cubic-bezier(0.22, 1, 0.36, 1) 70ms, opacity 200ms ease 70ms !important;
    z-index: 999980 !important;
}
.st-key-pv_radial_nav.pv-radial-open .pv-radial-fan-svg {
    transform: scale(1) !important;
    opacity: 1 !important;
    pointer-events: auto !important;
    transition-delay: 0ms !important;
}

/* Native Streamlit slice buttons positioned cleanly inside each of the 5 radial sectors */
.st-key-pv_radial_nav [class*="st-key-pv_nav_"] {
    position: absolute !important;
    left: 18px !important;
    top: 210px !important;
    width: 44px !important;
    height: 44px !important;
    transform: translate(-50%, -50%) scale(0.25) !important;
    opacity: 0 !important;
    pointer-events: none !important;
    z-index: 999984 !important;
    margin: 0 !important;
    transition:
        left 260ms cubic-bezier(0.22, 1, 0.36, 1),
        top 260ms cubic-bezier(0.22, 1, 0.36, 1),
        transform 240ms cubic-bezier(0.22, 1, 0.36, 1),
        opacity 180ms ease !important;
}
.st-key-pv_radial_nav.pv-radial-open [class*="st-key-pv_nav_"] {
    opacity: 1 !important;
    transform: translate(-50%, -50%) scale(1) !important;
    pointer-events: auto !important;
}

/* Radial Coordinates (Origin 0,210; r=128px; angles -72, -36, 0, +36, +72 deg) */
.st-key-pv_radial_nav.pv-radial-open .st-key-pv_nav_home     { left: 40px !important;  top: 88px !important;  transition-delay: 20ms !important; }
.st-key-pv_radial_nav.pv-radial-open .st-key-pv_nav_identify { left: 104px !important; top: 135px !important; transition-delay: 60ms !important; }
.st-key-pv_radial_nav.pv-radial-open .st-key-pv_nav_info     { left: 128px !important; top: 210px !important; transition-delay: 100ms !important; }
.st-key-pv_radial_nav.pv-radial-open .st-key-pv_nav_search   { left: 104px !important; top: 285px !important; transition-delay: 140ms !important; }
.st-key-pv_radial_nav.pv-radial-open .st-key-pv_nav_about    { left: 40px !important;  top: 332px !important; transition-delay: 180ms !important; }

/* Reverse staggered closing order */
.st-key-pv_radial_nav:not(.pv-radial-open) .st-key-pv_nav_about    { transition-delay: 0ms !important; }
.st-key-pv_radial_nav:not(.pv-radial-open) .st-key-pv_nav_search   { transition-delay: 30ms !important; }
.st-key-pv_radial_nav:not(.pv-radial-open) .st-key-pv_nav_info     { transition-delay: 60ms !important; }
.st-key-pv_radial_nav:not(.pv-radial-open) .st-key-pv_nav_identify { transition-delay: 90ms !important; }
.st-key-pv_radial_nav:not(.pv-radial-open) .st-key-pv_nav_home     { transition-delay: 120ms !important; }

/* Circular Lucide-Icon Slice Buttons */
.st-key-pv_radial_nav [class*="st-key-pv_nav_"] button {
    width: 44px !important;
    min-width: 44px !important;
    height: 44px !important;
    min-height: 44px !important;
    padding: 0 !important;
    border-radius: 50% !important;
    background-color: #FFFFFF !important;
    color: #14452B !important;
    border: 1.5px solid #8AC09C !important;
    box-shadow: 0 2px 8px rgba(20, 69, 43, 0.10) !important;
    position: relative !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    font-size: 0 !important;
    line-height: 0 !important;
    transition: background-color 0.16s ease, border-color 0.16s ease, box-shadow 0.16s ease, transform 0.16s ease !important;
}
.st-key-pv_radial_nav [class*="st-key-pv_nav_"] button * {
    font-size: 0 !important;
    color: transparent !important;
    width: 0 !important;
    height: 0 !important;
    overflow: hidden !important;
    margin: 0 !important;
}
.st-key-pv_radial_nav [class*="st-key-pv_nav_"] button::before {
    content: "" !important;
    width: 21px !important;
    height: 21px !important;
    display: block !important;
    background-color: #14452B !important;
    -webkit-mask-repeat: no-repeat !important;
    mask-repeat: no-repeat !important;
    -webkit-mask-position: center !important;
    mask-position: center !important;
    -webkit-mask-size: contain !important;
    mask-size: contain !important;
    transition: background-color 0.16s ease !important;
}

/* Active & Hover States with Subtle Botanical Green Glow */
.st-key-pv_radial_nav .pv-slice-active button,
.st-key-pv_radial_nav [class*="st-key-pv_nav_"] button[data-testid="stBaseButton-primary"] {
    background-color: #14452B !important;
    border-color: #14452B !important;
    box-shadow: 0 0 0 4px rgba(46, 125, 79, 0.25), 0 4px 12px rgba(20, 69, 43, 0.24) !important;
}
.st-key-pv_radial_nav .pv-slice-active button::before,
.st-key-pv_radial_nav [class*="st-key-pv_nav_"] button[data-testid="stBaseButton-primary"]::before {
    background-color: #FFFFFF !important;
}
.st-key-pv_radial_nav [class*="st-key-pv_nav_"] button:hover {
    background-color: #2E7D4F !important;
    border-color: #14452B !important;
    box-shadow: 0 0 0 5px rgba(46, 125, 79, 0.28), 0 4px 14px rgba(20, 69, 43, 0.26) !important;
    transform: scale(1.08) !important;
}
.st-key-pv_radial_nav [class*="st-key-pv_nav_"] button:hover::before {
    background-color: #FFFFFF !important;
}

/* Accessible Tooltip Pill on Hover / Focus */
.st-key-pv_radial_nav [class*="st-key-pv_nav_"] button[data-label]::after {
    content: attr(data-label) !important;
    position: absolute !important;
    left: 52px !important;
    top: 50% !important;
    transform: translateY(-50%) translateX(-4px) !important;
    background-color: #14452B !important;
    color: #FFFFFF !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.76rem !important;
    font-weight: 600 !important;
    line-height: 1.2 !important;
    padding: 5px 10px !important;
    border-radius: 999px !important;
    white-space: nowrap !important;
    box-shadow: 0 4px 12px rgba(20, 69, 43, 0.22) !important;
    opacity: 0 !important;
    pointer-events: none !important;
    transition: opacity 0.15s ease, transform 0.15s ease !important;
    z-index: 999999 !important;
}
.st-key-pv_radial_nav [class*="st-key-pv_nav_"] button[data-label]:hover::after,
.st-key-pv_radial_nav [class*="st-key-pv_nav_"] button[data-label]:focus-visible::after {
    opacity: 1 !important;
    transform: translateY(-50%) translateX(0) !important;
}

/* Embedded Lucide SVG Icons (Home, ScanSearch, BookOpen, Globe, Info) */
.st-key-pv_nav_home button::before {
    -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8'/%3E%3Cpath d='M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z'/%3E%3C/svg%3E") !important;
    mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8'/%3E%3Cpath d='M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z'/%3E%3C/svg%3E") !important;
}
.st-key-pv_nav_identify button::before {
    -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M3 7V5a2 2 0 0 1 2-2h2'/%3E%3Cpath d='M17 3h2a2 2 0 0 1 2 2v2'/%3E%3Cpath d='M21 17v2a2 2 0 0 1-2 2h-2'/%3E%3Cpath d='M7 21H5a2 2 0 0 1-2-2v-2'/%3E%3Ccircle cx='12' cy='12' r='3'/%3E%3Cpath d='m16 16-1.9-1.9'/%3E%3C/svg%3E") !important;
    mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M3 7V5a2 2 0 0 1 2-2h2'/%3E%3Cpath d='M17 3h2a2 2 0 0 1 2 2v2'/%3E%3Cpath d='M21 17v2a2 2 0 0 1-2 2h-2'/%3E%3Cpath d='M7 21H5a2 2 0 0 1-2-2v-2'/%3E%3Ccircle cx='12' cy='12' r='3'/%3E%3Cpath d='m16 16-1.9-1.9'/%3E%3C/svg%3E") !important;
}
.st-key-pv_nav_info button::before {
    -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z'/%3E%3Cpath d='M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z'/%3E%3C/svg%3E") !important;
    mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z'/%3E%3Cpath d='M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z'/%3E%3C/svg%3E") !important;
}
.st-key-pv_nav_search button::before {
    -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='10'/%3E%3Cpath d='M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20'/%3E%3Cpath d='M2 12h20'/%3E%3C/svg%3E") !important;
    mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='10'/%3E%3Cpath d='M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20'/%3E%3Cpath d='M2 12h20'/%3E%3C/svg%3E") !important;
}
.st-key-pv_nav_about button::before {
    -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='10'/%3E%3Cpath d='M12 16v-4'/%3E%3Cpath d='M12 8h.01'/%3E%3C/svg%3E") !important;
    mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='10'/%3E%3Cpath d='M12 16v-4'/%3E%3Cpath d='M12 8h.01'/%3E%3C/svg%3E") !important;
}

/* ── Global Plant Explorer Cards & Badges ──────────────────── */
.pv-exp-badges {
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
    margin-bottom: 0.4rem;
}
.pv-exp-badge {
    display: inline-block;
    padding: 0.14rem 0.5rem;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.02em;
}
.pv-exp-badge-exact {
    background: #D1E5D5;
    color: #083823;
    border: 1px solid rgba(8, 56, 35, 0.25);
}
.pv-exp-badge-approx {
    background: #FEF3C7;
    color: #92400E;
    border: 1px solid rgba(180, 83, 9, 0.28);
}
.pv-exp-badge-src {
    background: #F4F7F3;
    color: #234F38;
    border: 1px solid rgba(35, 79, 56, 0.22);
}
.pv-exp-card-body h3 {
    margin: 0 0 0.15rem 0;
    font-size: 1.08rem;
    color: #083823;
}
.pv-exp-sci {
    margin: 0 0 0.35rem 0;
    color: #234F38;
    font-size: 0.94rem;
}
.pv-exp-desc {
    margin-top: 0.35rem;
    font-size: 0.87rem;
    color: #36453C;
    line-height: 1.45;
}
.pv-exp-detail-hero h2 {
    margin: 0.2rem 0 0.45rem 0;
    color: #083823;
}
.pv-exp-tax-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
    gap: 0.65rem;
    margin-bottom: 1rem;
}
.pv-exp-tax-item {
    background: #FFFFFF;
    border: 1px solid rgba(8, 56, 35, 0.14);
    border-radius: 10px;
    padding: 0.65rem 0.85rem;
}
.pv-exp-tax-lbl {
    display: block;
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #516257;
    font-weight: 700;
}
.pv-exp-tax-val {
    display: block;
    font-size: 0.94rem;
    color: #083823;
    font-weight: 600;
    margin-top: 0.15rem;
}

/* ── Responsive Breakpoints (Mobile <= 768px) ────────────────── */
@media (max-width: 768px) {
    [data-testid="stMainBlockContainer"] {
        padding-left: 3.0rem !important;
        padding-right: 0.9rem !important;
    }
    .st-key-pv_radial_nav {
        top: max(76px, calc(28vh - 135px)) !important;
        width: 165px !important;
        height: 270px !important;
    }
    .st-key-pv_radial_nav > [data-testid="stVerticalBlock"] {
        width: 165px !important;
        height: 270px !important;
    }
    .pv-radial-trigger {
        top: 135px !important;
        width: 34px !important;
        height: 62px !important;
        border-radius: 0 31px 31px 0 !important;
    }
    .pv-radial-fan-svg {
        width: 138px !important;
        height: 270px !important;
        transform-origin: 0px 135px !important;
    }
    .st-key-pv_radial_nav [class*="st-key-pv_nav_"] {
        left: 14px !important;
        top: 135px !important;
        width: 34px !important;
        height: 34px !important;
    }
    .st-key-pv_radial_nav [class*="st-key-pv_nav_"] button {
        width: 34px !important;
        min-width: 34px !important;
        height: 34px !important;
        min-height: 34px !important;
    }
    .st-key-pv_radial_nav [class*="st-key-pv_nav_"] button::before {
        width: 17px !important;
        height: 17px !important;
    }
    .st-key-pv_radial_nav.pv-radial-open .st-key-pv_nav_home     { left: 26px !important; top: 57px !important; }
    .st-key-pv_radial_nav.pv-radial-open .st-key-pv_nav_identify { left: 66px !important; top: 87px !important; }
    .st-key-pv_radial_nav.pv-radial-open .st-key-pv_nav_info     { left: 82px !important; top: 135px !important; }
    .st-key-pv_radial_nav.pv-radial-open .st-key-pv_nav_search   { left: 66px !important; top: 183px !important; }
    .st-key-pv_radial_nav.pv-radial-open .st-key-pv_nav_about    { left: 26px !important; top: 213px !important; }
    .phyto-header, .pv-hero, .pv-hero-light {
        padding: 1.25rem 1.1rem;
    }
    .phyto-header h1, .pv-hero h1, .pv-hero-light h1 {
        font-size: 1.55rem;
    }
    .section-title {
        font-size: 1.22rem;
    }
    .info-grid, .guidance-grid {
        grid-template-columns: 1fr;
    }
    .st-key-pv_chatbot_fab {
        bottom: 14px !important;
        right: 12px !important;
        min-width: 195px;
    }
    .st-key-pv_chatbot {
        bottom: 10px !important;
        right: 12px !important;
        left: 12px !important;
        width: auto !important;
        max-height: 76vh !important;
    }
    [data-testid="stLayoutWrapper"]:has(> .st-key-pv_chatbot_messages),
    .st-key-pv_chatbot_messages {
        height: 155px !important;
        max-height: 155px !important;
        min-height: 0 !important;
    }
}
</style>
        """,
        unsafe_allow_html=True,
    )
