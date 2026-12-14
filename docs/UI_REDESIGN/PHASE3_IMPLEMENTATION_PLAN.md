# PhytoVision — Phase 3: Design Asset Retrieval and Implementation Plan

**Project ID:** `projects/8412812090980856548` (`PhytoVision Plant Identifier UI`)  
**Design System:** `PhytoVision - Design System` (`assets/canvas_node_node_7567603383001022598`)  
**Target Application:** `submission_app/app.py` (Python Streamlit)  
**Status:** Phase 3 Preparation Complete (Zero `submission_app/` code modified; backup preserved at `backups/submission_app_pre_redesign_20261214/`)

---

## 1. Asset Retrieval Status

### Retrieved & Saved Assets (`docs/UI_REDESIGN/stitch_assets/`)
1. `docs/UI_REDESIGN/stitch_assets/design_system.md` — Full `PhytoVision — Botanical AI Design System` specification (overview, light/dark color tokens, typography scale, spacing, elevation, shapes, motion, voice & content strategy).
2. `docs/UI_REDESIGN/stitch_assets/design_tokens.json` — Structured JSON tokens (`radius`, `surface`, `type`, `spacing`, `colors`).
3. Canonical Stitch component HTML sticker sheets (`docs/UI_REDESIGN/stitch_assets/components/`):
   - `alert.html` (`alert-info`, `alert-warning`)
   - `badge.html` (`badge-status`, `badge-numeric`, `badge-warning`)
   - `button.html` (`button-primary`, `button-secondary`, `button-tertiary`, `button-primary-disabled`, `button-icon`, `button-with-icon`)
   - `card.html` (`card-elevated`, `card-action`, `card-interactive`)
   - `input-field.html` (`input-field-search`)

### Screens Not Retrieved via MCP (Manual Export Note)
- **All 10 individual screen HTML/PNG files** (`Home / Dashboard`, `Identify Plant`, `Prediction Result`, `Plant Information`, `About Project` — Desktop & Mobile):
  - In Phase 2, `list_screens` returned empty `screenshot: {}` objects and `get_screen` / `download_file` timed out (`server name stitch failed to load: sending "tools/call": failed to read body: context canceled`).
  - In Phase 3, `call_mcp_tool` is not exposed in the active session toolset (`unknown tool: "call_mcp_tool"`), so sequential `get_screen` / `download_file` calls could not execute.
- **Is manual export required?**
  - **Optional / Recommended if exact per-screen pixel layout is needed:** Export the 10 screens from the Google Stitch web UI into `docs/UI_REDESIGN/stitch_assets/screens/` before Phase 4.
  - **Otherwise, Phase 4 can proceed directly** using the complete retrieved `design_system.md`, `design_tokens.json`, and 5 canonical component HTML files alongside the Phase 1/2 screen inventory.

---

## 2. Preserved Design Tokens

- **Colors (Light Mode):**
  - Primary: `#083823` (`on-primary: #FFFFFF`)
  - Primary Container: `#234F38` (`on-primary-container: #CBEAD6`)
  - Secondary: `#516257` (`on-secondary: #FFFFFF`)
  - Secondary Container: `#D1E5D5` (`on-secondary-container: #24342A`)
  - Background / Surface: `#F9FAF6` (`surface-container-low: #F3F4F0`, `surface-container: #EDEEEA`)
  - Card Surface (`surface-container-lowest`): `#FFFFFF`
  - Outline Variant: `#C1C9C1`
  - Warning: `#B45309` (`warning-container: #FEF3C7`, `on-warning-container: #78350F`)
  - Error: `#BA1A1A` (`error-container: #FFDAD6`)
- **Typography:**
  - `Crimson Pro` (weights 600, 700) — Display & editorial botanical headings
  - `Lato` (weights 400, 700) — UI body, titles, and labels
  - `Spline Sans Mono` (weight 500) — Model probability scores (`tabular-nums`) and taxonomic metadata

---

## 3. Screen-to-Component Mapping (Stitch → Streamlit)

| Stitch Screen (Desktop & Mobile) | Streamlit Target | Stitch Components Used | Streamlit / CSS Recreation |
|---|---|---|---|
| **Global Shell & Navigation** | `submission_app/.streamlit/config.toml`, `ui/styles.py`, `ui/sidebar.py` | Design tokens, `badge-status` | `.streamlit/config.toml` sets `#083823` primary, `#F9FAF6` background, `#F3F4F0` secondary surface, `#1A1C1A` text. Sidebar uses tonal `#083823`→`#234F38` gradient or clean botanical surface with `Lato` nav items (`st.radio`) + `Stage 8H` / `Fallback` status pill. |
| **Home / Dashboard** (`node_13422877503026306372`, `node_10726883294518256274`) | `pages_app/home.py` | Hero banner (`display-lg`), `card-elevated`, `card-action`, `badge-status` | Editorial `Crimson Pro` hero banner (`24px` radius, `#083823`–`#234F38`); 4-column KPI strip (`17`, `4 Parts`, `92.69%`, `MobileNetV2`) using `Spline Sans Mono` values; 3-column objectives; 17-species `badge-status` pills (`#D1E5D5`); 4-column plant-part cards (`#FFFFFF`, `16px` radius, hairline `#C1C9C1`). |
| **Identify Plant** (`node_10097008615884377599`, `node_16817621600841470487`) | `pages_app/identify.py` (upload state) | `alert-info`, `alert-warning`, `button-primary`, `button-tertiary` | Compact 2-column `alert-info` guidance banner; styled `st.file_uploader` dropzone (`24px` radius, dashed `#C1C9C1`); 2-column preview (`16px` rounded frame) + `Identify Plant` (`type="primary"`) & `Clear / Reset` (`type="secondary"`). |
| **Prediction Result** (`node_17819085914226859839`, `node_10967317113004311102`) | `pages_app/identify.py` (result state) | `alert-warning`, `alert-info`, `badge-numeric`, `badge-warning`, `card-elevated` | Uncertainty banner (`#FEF3C7` for moderate/high, `#D1E5D5` for concentrated); `card-elevated` top prediction with `Crimson Pro` species title + `badge-numeric` (`Spline Sans Mono` score); top-3 probability bars (`#083823` / `#B45309`); `st.radio` species confirmation; `st.tabs` (`Overview`, `Uses & Medicinal`, `Cultivation & Cautions`) for botanical cards. |
| **Plant Information** (`node_13570387636004805705`, `node_11604867344877318078`) | `pages_app/plant_info.py` | `input-field-search`, `card-elevated`, `alert-warning` | Search filter (`st.text_input` styled like `input-field-search`) + `st.selectbox` profile selector; `card-elevated` botanical profile; `st.expander` (lazy or compact) for browsing all 17 profiles; `alert-warning` / tonal disclaimer. |
| **About Project** (`node_10006022978380109734`, `node_5620760507994354985`) | `pages_app/about.py` | `card-elevated`, `badge-status`, `badge-numeric` | Overview `card-elevated`; 3-column tech stack cards; 2-column methodology + live `get_active_model_info()` checkpoint card (`Spline Sans Mono` specs, Stage 8H internal `92.69%`, external `49.21%`/`51.76%`, and Stage 9 preliminary `54.29%` note if desired); 5-step preprocessing pipeline card. |

---

## 4. Responsive Behaviour (`1280px` Desktop ↔ `390px` Mobile)

- **Grid Stacking:** Streamlit `st.columns` stacks columns vertically below `640px`. Avoid fixed `min-height` on cards (`140px`/`160px`) so mobile cards size naturally to content.
- **Typography Scaling (`@media (max-width: 768px)`):**
  - Hero `display-lg`: `48px` → `32px` (`line-height: 38px`)
  - Section `headline-lg`: `36px` → `28px` (`line-height: 34px`)
  - Card padding: `24px` (`gutter-lg`) → `16px` (`gutter-md`)
- **Touch Targets:** Primary/secondary buttons retain `min-height: 44px` and `12px` border radius (`md`) on mobile.

---

## 5. Phase 4 Implementation Sequence

1. **Theme Configuration:** Create `submission_app/.streamlit/config.toml` with Light Mode Stitch palette (`#083823`, `#F9FAF6`, `#F3F4F0`, `#1A1C1A`).
2. **Global Stylesheet (`submission_app/ui/styles.py`):** Load `Crimson Pro`, `Lato`, and `Spline Sans Mono`; replace legacy CSS tokens with Stitch design tokens, `alert-*`, `badge-*`, `card-*`, `score-bar-*`, and `@media (max-width: 768px)` responsive rules.
3. **Sidebar (`submission_app/ui/sidebar.py`):** Apply refined Stitch styling while keeping the exact 4 `PAGES` and `get_active_model_info()` status tag intact.
4. **Home (`submission_app/pages_app/home.py`):** Update hero, KPI strip, objectives, 17-species chips, and 4-part cards.
5. **Identify & Results (`submission_app/pages_app/identify.py`):** Update guidance panel, uploader styling, uncertainty banner, result card, top-3 bars, and `st.tabs` botanical section — keeping `predict()`, `preprocess_image()`, `MAX_UPLOAD_BYTES`, and all `st.session_state` keys identical.
6. **Plant Information (`submission_app/pages_app/plant_info.py`):** Add `st.text_input` search filter above `st.selectbox` and apply Stitch card/alert styling.
7. **About Project (`submission_app/pages_app/about.py`):** Update overview, tech grid, methodology, model config, and preprocessing cards.
8. **Verification:** Run `streamlit.testing.v1.AppTest` across all 4 pages + test image prediction flow, and inspect live at `http://localhost:8505`.
