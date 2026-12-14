# PhytoVision UI/UX Redesign — Phase 2: Stitch Design Inspection

**Google Stitch Project:** `PhytoVision Plant Identifier UI` (`projects/8412812090980856548`)  
**Project Type:** `DESIGN_V2` (`PRIVATE`, updated `2026-12-14T15:51:04.385612Z`)  
**Target Application:** Python Streamlit (`submission_app/app.py`)  
**Inspection Mode:** Strictly READ-ONLY (no Stitch designs, application code, models, preprocessing, or `plants.json` modified)

---

## 1. Project & Design-System Identifiers

- **Project Resource Name:** `projects/8412812090980856548`
- **Design System Resource Name:** `assets/canvas_node_node_7567603383001022598` (`PhytoVision - Design System`, canvas node `node_7567603383001022598`, `960 × 1440`)
- **Project Thumbnail Screenshot:** `projects/8412812090980856548/files/7370689921597529555`

---

## 2. Desktop & Mobile Screen Inventory (All 10 Requested Screens Present)

Retrieved via `get_project` and `list_screens`:

| # | Requested View | Stitch Screen Title | Screen ID (`projects/8412812090980856548/screens/...`) | Device | Dimensions | HTML Resource (`files/...`) |
|---|---|---|---|---|---|---|
| 1 | Home / Dashboard — Desktop | `Home / Dashboard` | `node_13422877503026306372` | `DESKTOP` | `1280 × 1830` | `node_13422877503026306372` |
| 2 | Home / Dashboard — Mobile | `Home / Dashboard (Mobile)` | `node_10726883294518256274` | `MOBILE` | `390 × 2314` | `node_10726883294518256274` |
| 3 | Identify Plant — Desktop | `Identify Plant` | `node_10097008615884377599` | `DESKTOP` | `1280 × 1024` | `node_10097008615884377599` |
| 4 | Identify Plant — Mobile | `Identify Plant (Mobile)` | `node_16817621600841470487` | `MOBILE` | `390 × 1294` | `node_16817621600841470487` |
| 5 | Prediction Result — Desktop | `Prediction Result` | `node_17819085914226859839` | `DESKTOP` | `1280 × 1024` | `node_17819085914226859839` |
| 6 | Prediction Result — Mobile | `Prediction Result (Mobile)` | `node_10967317113004311102` | `MOBILE` | `390 × 1340` | `node_10967317113004311102` |
| 7 | Plant Information — Desktop | `Plant Information` | `node_13570387636004805705` | `DESKTOP` | `1280 × 1584` | `node_13570387636004805705` |
| 8 | Plant Information — Mobile | `Plant Information (Mobile)` | `node_11604867344877318078` | `MOBILE` | `390 × 1964` | `node_11604867344877318078` |
| 9 | About Project — Desktop | `About Project` | `node_10006022978380109734` | `DESKTOP` | `1280 × 1108` | `node_10006022978380109734` |
| 10 | About Project — Mobile | `About Project (Mobile)` | `node_5620760507994354985` | `MOBILE` | `390 × 1670` | `node_5620760507994354985` |

### Missing / Unretrieved Elements (Explicitly Recorded)
- **Per-screen HTML bodies & per-screen screenshots:** `list_screens` returned empty `screenshot: {}` objects for all 10 screens, and `get_screen` / `download_file` failed during this session with `server name stitch failed to load: sending "tools/call": failed to read body: context canceled`. Therefore, individual screen HTML layouts were not retrieved in Phase 2; all design tokens and canonical HTML components below were extracted directly from `list_design_systems`.

---

## 3. Design System Details (`PhytoVision — Botanical AI Design System`)

### Colour Palette (Light Mode — Primary Streamlit Target)
- **Primary:** `#083823` (`on-primary: #FFFFFF`), `primary-container: #234F38` (`on-primary-container: #CBEAD6`)
- **Secondary:** `#516257` (`on-secondary: #FFFFFF`), `secondary-container: #D1E5D5` (`on-secondary-container: #24342A`)
- **Tertiary:** `#4F2227` (`on-tertiary: #FFFFFF`), `tertiary-container: #6A383C` (`on-tertiary-container: #FFDADB`)
- **Surfaces & Backgrounds:**
  - `background` / `surface` / `surface-bright`: `#F9FAF6` (Warm Alabaster White)
  - `surface-container-lowest`: `#FFFFFF` (elevated cards)
  - `surface-container-low`: `#F3F4F0`
  - `surface-container`: `#EDEEEA`
  - `surface-container-high`: `#E8E8E5`
  - `surface-container-highest`: `#E2E3DF`
  - `surface-variant`: `#DDE5DC` (`on-surface-variant: #414943`)
  - `on-surface` / `on-background`: `#1A1C1A`
  - `outline`: `#717972`, `outline-variant`: `#C1C9C1`
- **Semantic Status:**
  - **Success:** `#1B5E3A` (`success-container: #D1E5D5`, `on-success-container: #083823`)
  - **Warning:** `#B45309` (`warning-container: #FEF3C7`, `on-warning-container: #78350F`)
  - **Error:** `#BA1A1A` (`error-container: #FFDAD6`, `on-error-container: #93000A`)
- **Dark Mode Tokens (also defined in Stitch):** `background/surface: #111412`, `primary: #A2D1B3`, `secondary: #B8CBBD`, `surface-container-lowest: #0C0F0D`, `on-surface: #E2E3DF`.

### Typography
- **Display / Editorial Headlines:** `Crimson Pro`
  - `display-lg`: `48px` / `700` / line-height `54px` / `-0.5px` (`display-lg-mobile`: `32px` / `38px` / `-0.25px`)
  - `headline-lg`: `36px` / `600` / line-height `42px` / `-0.25px` (`headline-lg-mobile`: `28px` / `34px`)
  - `headline-md`: `26px` / `600` / line-height `32px`
- **UI Body & Titles:** `Lato`
  - `headline-sm`: `20px` / `700` / `28px`
  - `title-lg`: `18px` / `700` / `26px`
  - `title-md`: `16px` / `700` / `24px` / `0.1px`
  - `body-lg`: `16px` / `400` / `26px`
  - `body-md`: `14px` / `400` / `22px`
  - `body-sm`: `12px` / `400` / `18px` / `0.1px`
  - `label-lg`: `14px` / `700` / `20px` / `0.2px`
  - `label-md`: `12px` / `700` / `16px` / `0.3px`
  - `label-sm`: `11px` / `700` / `14px` / `0.4px`
- **Monospace (Scores & Taxonomic Codes):** `Spline Sans Mono`
  - `mono-md`: `13px` / `500` / `20px`
  - `mono-sm`: `11px` / `500` / `16px` / `0.2px`

### Spacing, Shapes, Shadows & Motion
- **Layout Grid:** Fixed-max-width `1280px` (`max-w-7xl`) desktop; `390px` mobile; `8px` base unit (`gutter-xs: 4px`, `gutter-sm: 8px`, `gutter-md: 16px`, `gutter-lg: 24px`, `gutter-xl: 32px`, `section: 48px`, `page-margin: 24px`).
- **Border Radius:** `sm: 6px`, `DEFAULT: 10px`, `md: 12px` (buttons/inputs), `lg: 16px` (cards/frames), `xl: 24px` (hero/dropzones), `full: 9999px` (pills/badges).
- **Elevation:** Tonal surface layering (`#F9FAF6` → `#F3F4F0` → `#FFFFFF`) with `shadow-sm` and hairline `outline-variant` (`#C1C9C1`) borders.
- **Motion:** `150ms ease-out` for state changes; `250ms cubic-bezier(0.2, 0, 0, 1)` for surface enter; respects `prefers-reduced-motion`.

---

## 4. Stitch Component Inventory (`components/*.html` in `manifestJson`)

1. **Alerts (`components/alert.html`):**
   - `alert-info`: sage-tinted (`bg-light-secondary-container/70`, `#D1E5D5`) info callout with `info` Material Symbol.
   - `alert-warning`: amber (`#FEF3C7` / `#78350F`) AI uncertainty & disclaimer banner.
2. **Badges (`components/badge.html`):**
   - `badge-status`: rounded pill (`#D1E5D5` / `#24342A`), e.g. `17 Species Supported`.
   - `badge-numeric`: rounded pill (`#083823` / `#FFFFFF`) with `Spline Sans Mono` `tabular-nums` score.
   - `badge-warning`: amber pill (`#FEF3C7` / `#78350F`), e.g. `AI Estimate`.
3. **Buttons (`components/button.html`):**
   - `button-primary` (`#083823`), `button-secondary` (`#D1E5D5`), `button-tertiary` (outlined `#FFFFFF` + `#C1C9C1`), `button-primary-disabled`, `button-icon` (`40×40` circle), `button-with-icon` (`photo_camera`).
4. **Cards (`components/card.html`):**
   - `card-elevated`: `#FFFFFF` card, `16px` radius, hairline border, `shadow-sm`, top media/icon area + `Crimson Pro` heading + `Spline Sans Mono` italic taxonomy.
   - `card-action`: `#FFFFFF` card with header, body, and bordered action footer.
   - `card-interactive`: hover-elevated (`hover:shadow-md`, `hover:border-light-primary/40`) card with `arrow_forward`.
5. **Input Field (`components/input-field.html`):**
   - `input-field-search`: search input with left `search` icon and `#083823` focus ring.

---

## 5. Mapping Stitch Designs to Existing `submission_app/`

| Stitch Screen(s) | Existing Streamlit File | Mapping & Streamlit Implementation Strategy |
|---|---|---|
| `Home / Dashboard` (Desktop + Mobile) | `submission_app/pages_app/home.py` | Hero banner (`Crimson Pro` display heading, `#083823`–`#234F38`), 4-card KPI strip, 3-column objectives, 17-species `badge-status` chips, 4-part cards. |
| `Identify Plant` (Desktop + Mobile) | `submission_app/pages_app/identify.py` (pre-prediction) | `alert-info` upload guidance panel; styled `st.file_uploader` dropzone (`24px` radius); 2-column image preview + `Identify Plant` (`primary`) & `Try Another Photo` / `Clear / Reset` (`secondary`) buttons. |
| `Prediction Result` (Desktop + Mobile) | `submission_app/pages_app/identify.py` (post-prediction) | `alert-warning` / `alert-info` uncertainty banner; elevated prediction card with `badge-numeric` (`Spline Sans Mono`); top-3 probability bars; `st.radio` species confirmation; `st.tabs` for botanical details (`Overview`, `Uses & Medicinal`, `Cultivation & Cautions`). |
| `Plant Information` (Desktop + Mobile) | `submission_app/pages_app/plant_info.py` | Searchable `st.text_input` / `st.selectbox` profile selector + `card-elevated` botanical profile layout + `alert-warning` disclaimer. |
| `About Project` (Desktop + Mobile) | `submission_app/pages_app/about.py` | Overview card, 3-column technology grid, 2-column methodology + `get_active_model_info()` checkpoint card, preprocessing stepper. |
| Persistent Top Nav / Mobile Drawer | `submission_app/ui/sidebar.py` & `styles.py` | Keep `st.sidebar` navigation (`Home`, `Identify Plant`, `Plant Information`, `About Project`) restyled to `#083823` / `#F3F4F0` (or clean tonal sidebar) + `.streamlit/config.toml` light theme. |

---

## 6. Implementation Recommendations & Technical Limitations

1. **Create `submission_app/.streamlit/config.toml`:** Set `primaryColor="#083823"`, `backgroundColor="#F9FAF6"`, `secondaryBackgroundColor="#F3F4F0"`, `textColor="#1A1C1A"` so all native Streamlit widgets inherit the Stitch palette cleanly.
2. **Load Stitch Fonts & Material Symbols:** Replace `Playfair Display` + `Inter` in `submission_app/ui/styles.py` with Google Fonts for `Crimson Pro`, `Lato`, `Spline Sans Mono`, and `Material Symbols Outlined`.
3. **Avoid Raw HTML Wrapping Interactive Widgets:** Stitch's `card-action` and `input-field-search` must map to `st.container(border=True)`, `st.button`, `st.text_input`, and `st.file_uploader` rather than nesting widgets inside `st.markdown` HTML divs.
4. **Responsive Mobile Breakpoints (`390px`):** Streamlit's `st.columns` stacks automatically below `640px`, but custom CSS media queries (`@media (max-width: 768px)`) should scale `display-lg` (`48px` → `32px`) and `headline-lg` (`36px` → `28px`) to match Stitch's `-mobile` tokens.
5. **Strict Preservation:** Keep `submission_app/model_utils.py`, `models/`, `plants.json`, `predict()`, `preprocess_image()`, and all `st.session_state` keys (`last_prediction`, `last_image_key`, `uploader_key`, `confirm_*`) untouched.
6. **Follow-Up Before Phase 3 (Optional):** If exact per-screen section ordering from the 10 Stitch screens is needed, retry `get_screen` / `download_file` in a fresh turn or export the screen HTML from the Stitch web UI, since those two MCP calls timed out in this session.
