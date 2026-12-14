# PhytoVision AI — Live Presentation & Demonstration Guide

## 1. Problem Statement & Proposed Solution (2 mins)
- **Problem:** Models trained mostly on harvested fruit images fail on real-world leaves, flowers, and stems, and standard softmax classifiers can appear overconfident on unsupported species.
- **Solution:** Data-centric MobileNetV2 pipeline (`dataset_stage8g/`, 15,037 deduplicated observation-grouped images) + Stage 8H model + Streamlit UI with Top-3 predictions, entropy-based uncertainty banners, and verified 17-species botanical guides.

## 2. System Architecture & Dataset (2 mins)
- Show the pipeline: `Upload (JPG/PNG) -> PIL verify() -> 224x224 RGB -> MobileNetV2 (internal Rescaling 1/127.5, -1) -> 17-class Softmax + Uncertainty + plants.json`.
- Highlight `StratifiedGroupKFold` (zero observation/duplicate leakage across splits) and multi-source curation (`iNaturalist` + `Wikimedia Commons`).

## 3. Model Training & Quantitative Results (2 mins)
- Two-phase MobileNetV2: Phase 1 frozen backbone (`1e-3`) + Phase 2 upper-40-layer fine-tuning (`1.5e-5`, BatchNorm frozen), selected by validation Macro-F1 (`0.8221`).
- **Internal Grouped Test (`n = 2,148`):** `92.69%` Top-1, `98.09%` Top-3, `0.7916` Macro-F1.
- **External Benchmarks (previously consulted):**
  - iNaturalist (`n=189`): `32.80%` (Original) → **`49.21%` (Stage 8H)** (`Flower 70.37%`, `Leaf 39.22%`).
  - Wikimedia (`n=85`): `32.94%` (Original) → **`51.76%` (Stage 8H)** (`Flower 65.38%`, `Leaf 44.68%`).

## 4. Live Streamlit Demonstration (3–4 mins)
Launch command:
```powershell
.\.venv\Scripts\streamlit.exe run submission_app\app.py
```
1. **Home & About Project:** Show the 17 supported species and Stage 8H configuration card.
2. **Live Image Prediction (`Identify Plant`):**
   - Upload a **Fruit** or **Flower** image (e.g., Mango/Banana/Dragon Fruit) -> show `Identify Plant`, Top-3 scores, uncertainty banner, and `plants.json` botanical details (including **Banana**).
   - Click **Clear / Reset** -> upload an invalid/corrupt file to demonstrate graceful error handling.
3. **Plant Information:** Browse all 17 species records.

## 5. Limitations & Future Scope (1 min)
- State honestly: `Stem` (`0/8` on iNat) and `Leaf` (`39%–45%`) still need more verified field data; four-part generalization is not claimed; closed-set softmax cannot reject unknown species automatically.
- Future scope: Execute Stage 9 team-collected blind evaluation (`dataset_team_blind_stage9/`) and add embedding-based out-of-distribution rejection.
