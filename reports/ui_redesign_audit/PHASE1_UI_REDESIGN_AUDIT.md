# PhytoVision UI/UX Redesign — Phase 1: Audit and Backup

**Project Root:** `C:\Users\deeks\OneDrive\Documents\mini_project\PhytoVision-AI`  
**Main Submission Application:** `submission_app/app.py`  
**Audit Date:** 2026-12-14  
**Status:** Phase 1 Audit & Backup Complete (Zero Application Code Modified)

---

## 1. Existing Application Architecture

- **Frontend Framework:** Python **Streamlit** (`layout="wide"`, `initial_sidebar_state="expanded"`).
- **Entry Point:** `submission_app/app.py`
  - Configures page metadata (`page_title="PhytoVision"`, `page_icon="🌿"`).
  - Calls `inject_css()` from `submission_app/ui/styles.py`.
  - Calls `render_sidebar()` from `submission_app/ui/sidebar.py` and routes between 4 pages via `st.radio`.
- **Model & Data Layer (`submission_app/model_utils.py`):**
  - Primary model: `submission_app/models/stage8h_best_model.keras` (MobileNetV2, 17 classes, `224 × 224 × 3` RGB, internal `Rescaling(1/127.5, offset=-1)`).
  - Fallback model: `submission_app/models/phytovision_17species_final.keras`.
  - Class labels: `submission_app/models/class_names_17.txt`.
  - Botanical database: `submission_app/plants.json`.
  - Note: No `.streamlit/config.toml` exists in the project root or `submission_app/`.

---

## 2. Page and Component Inventory

| File | Role | Key UI Components & Functionality |
|---|---|---|
| `submission_app/ui/styles.py` | Global CSS injection | Imports Google Fonts (`Inter`, `Playfair Display`); defines CSS variables (`--green-dark: #1a5c38`, `--green-mid: #2d7a4f`, `--green-light: #4caf50`, `--green-pale: #e8f5e9`, `--orange-warn: #e65100`); styles `.phyto-header`, `.section-title`, `.info-card`, `.info-grid`, `.species-badge`, `.metric-pill`, `.guidance-panel`, `.ood-banner` (`.ood-ok`, `.ood-mid`, `.ood-high`), `.prediction-card`, `.score-row` / `.score-bar-fill`, `.disclaimer`, `.phyto-footer`. |
| `submission_app/ui/sidebar.py` | Navigation & status | Gradient green sidebar with `🌿 PhytoVision` branding, `st.radio` navigation (`Home`, `Identify Plant`, `Plant Information`, `About Project`), 17 supported species list, 4 supported parts with `*Stem & Leaf accuracy remain limited` note, and footer showing active model (`Stage 8H` or `Fallback`). |
| `submission_app/pages_app/home.py` | Home page | `.phyto-header` hero banner; 2-column intro (`What is PhytoVision?` `.info-card` + 4 `.metric-pill` stats: `17`, `4 Parts`, `92.69%`, `MobileNetV2`); 3-column `Project Objectives` cards; 17 `.species-badge` pills; 4-column `Supported Plant Parts` cards. |
| `submission_app/pages_app/identify.py` | Identify Plant page | Persistent `.guidance-panel` (4 items: 17 species, part reliability, photo tips, closed-set limitation); `st.file_uploader` (JPG/JPEG/PNG, 15 MB guard, `verify()` + `exif_transpose`); 2-column image preview + `Identify Plant` / `Clear / Reset` buttons; `.ood-banner` uncertainty alert (entropy + top-1/top-2 margin); `.prediction-card` + Top-3 `.score-bar-fill` progress bars; `st.radio` user species confirmation (`Not sure`, `Yes`, `No`); `render_botanical_cards()` + disclaimer. |
| `submission_app/pages_app/plant_info.py` | Plant Information page | `.phyto-header`; `st.selectbox` over `plants.json` profiles with emoji icons; `render_botanical_cards()` for selected species; `st.expander("View All Plant Profiles")` rendering all 17 profiles; `.disclaimer` banner. |
| `submission_app/pages_app/about.py` | About Project page | `.phyto-header`; Project Overview `.info-card`; 3-column `Technologies Used` grid (6 cards); 2-column `AI Methodology & Training Details` + `Model Configuration` (`get_active_model_info()`); `Inference Preprocessing Pipeline` ordered list. |

---

## 3. Existing UI/UX Problems Observed

1. **Over-reliance on raw HTML blocks inside `st.markdown`:** Nearly all cards, grids, progress bars, and banners are handcrafted HTML strings in `styles.py` and page modules, making spacing, alignment, and responsiveness harder to maintain consistently across viewports.
2. **Global sidebar CSS wildcard (`[data-testid="stSidebar"] * { color: var(--white) !important; }`):** Forces white text onto every descendant inside the sidebar, which can clash with Streamlit's native widget focus states, tooltips, or dark/light theme overrides if `.streamlit/config.toml` is absent.
3. **Typography & Emoji-heavy Hierarchy:** Uses standard emojis (`🌿`, `🔍`, `📚`, `ℹ️`, `🎯`, `🛡️`) for navigation and cards rather than cohesive SVG/iconography; `Playfair Display` + `Inter` are loaded via `@import` inside `<style>`, which causes a brief font flash on initial Streamlit render.
4. **Dense Identify Flow (`identify.py`):** Guidance panel, uploader, image preview, action buttons, uncertainty banner, prediction card, top-3 bars, user confirmation radio, and multi-card botanical details stack vertically into a very long scroll once an image is predicted.
5. **Fixed `min-height` cards:** Cards on `Home` (`min-height:160px`) and `About` (`min-height:140px`) can look unevenly padded when text wraps at narrower tablet/mobile widths.
6. **Expander Performance on `Plant Information`:** `with st.expander("📋 View All Plant Profiles"):` renders all 17 full botanical card sets at once in the DOM even when collapsed.
7. **Missing `.streamlit/config.toml`:** No explicit Streamlit theme configuration exists, so native Streamlit widgets (buttons, file uploader, selectbox, radio) inherit Streamlit defaults rather than matching the custom botanical palette seamlessly.

---

## 4. Verification & Screenshot Status

- **Live Server & `AppTest` Verification:**
  - `submission_app/app.py` was started on `http://localhost:8505` and verified running cleanly.
  - `streamlit.testing.v1.AppTest` verified all 4 routes (`Home`, `Identify Plant`, `Plant Information`, `About Project`) render with zero exceptions.
- **Screenshot Capture Status (`reports/ui_redesign_audit/screenshots/`):**
  - Automated browser screenshot capture via Chrome DevTools (`browser` subagent) was **blocked** because Chrome remote debugging is not enabled on the host (`Could not find DevToolsActivePort ... (ENOENT)`), and neither `playwright` nor `selenium` is installed in `.venv`.
  - Directory created at `reports/ui_redesign_audit/screenshots/` for storing the 6 baseline screenshots (`01_home.png`, `02_identify_plant.png`, `03_image_upload.png`, `04_prediction_results.png`, `05_plant_information.png`, `06_about_project.png`) once Chrome remote debugging (`chrome://inspect/#remote-debugging`) is enabled or screenshots are captured manually.

---

## 5. Backup & Git Status Details

- **Git Status:** `C:\Users\deeks\OneDrive\Documents\mini_project\PhytoVision-AI` is **not** a Git repository (`fatal: not a git repository`).
- **Pre-Redesign Backup Created:**
  - Full untouched copy of `submission_app/` saved to:
    `backups/submission_app_pre_redesign_20261214/` (excluding `__pycache__`).
  - Contains original `app.py`, `model_utils.py`, `plants.json`, `requirements.txt`, `models/`, `pages_app/`, and `ui/` so we can roll back instantaneously at any point.

---

## 6. Recommended Components for Redesign (Google Stitch → Streamlit)

1. **Unified `.streamlit/config.toml` Theme:** Define primary botanical green, crisp off-white/surface background, secondary card surface, dark forest text, and sans-serif font defaults so native Streamlit widgets match the Stitch design without `!important` hacks.
2. **Hero & Metric Strip (`Home`):** Clean editorial hero banner with crisp CTA hint, balanced 4-card KPI strip, and a compact, scannable 17-species grid + 4-part capability cards.
3. **Streamlined Two-Column Workspace (`Identify Plant`):**
   - Collapsible or compact upload guidance bar.
   - Drag-and-drop uploader + preview + primary/reset actions in a balanced split.
   - Cleaner hierarchical result presentation: prominent status/uncertainty pill, top species prediction card, sleek top-3 confidence bars, and tabbed or segmented botanical details (`Overview`, `Uses & Medicinal`, `Cultivation & Cautions`) to eliminate excessive vertical scrolling.
4. **Searchable/Filterable `Plant Information` View:** Clean species selector + optional quick filter/grid cards without eagerly rendering all 17 expanded profiles in one heavy DOM block.
5. **Structured `About Project` Architecture & Evaluation Summary:** Crisp 2-column methodology + model checkpoint cards, pipeline stepper, and transparent benchmark summary (including internal test vs external/Stage 9 limitations).

---

## 7. Compatibility Considerations: Translating Google Stitch Designs into Streamlit

1. **No arbitrary React/HTML event handlers:** Google Stitch outputs static HTML/Tailwind/CSS or React-style layouts. Every interactive control (navigation, file upload, buttons, tabs, radio confirmations, selectboxes) **must** map to native Streamlit widgets (`st.radio`, `st.button`, `st.file_uploader`, `st.tabs`, `st.selectbox`, `st.expander`).
2. **CSS Scoping & Streamlit DOM Selectors:** Tailwind utility classes from Stitch will not exist unless compiled or translated into vanilla CSS injected via `st.markdown("<style>...</style>", unsafe_allow_html=True)`. Target stable `data-testid` attributes (`stSidebar`, `stAppViewContainer`, `stFileUploader`, `stMetric`) carefully and avoid brittle generated emotion/hashed class names.
3. **HTML Cards (`unsafe_allow_html=True`) Limitations:** Static display cards, badges, metric pills, and custom progress bars work well via `st.markdown(..., unsafe_allow_html=True)`, but **never** nest interactive Streamlit widgets inside raw HTML `<div>` wrappers (Streamlit renders widgets in its own React tree outside `st.markdown` blocks). Use `st.container(border=True)` or `st.columns` to group interactive widgets visually.
4. **Execution Model & State Preservation:** Streamlit reruns the full script on every interaction. Preserve `st.session_state["last_prediction"]`, `st.session_state["last_image_key"]`, `st.session_state["uploader_key"]`, and confirmation keys (`confirm_*`) intact so redesigning layouts never breaks upload/reset/prediction state.
5. **Model & Preprocessing Isolation:** Keep `submission_app/model_utils.py`, `models/`, `plants.json`, and `predict()` / `preprocess_image()` completely untouched during all UI/UX phases.
