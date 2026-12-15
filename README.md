# PhytoVision — AI Plant Identification & Botanical Information System

AI-based 17-species plant identification and botanical information application built with **Python**, **Streamlit**, and **TensorFlow/Keras (MobileNetV2)**.

## Key Features

- **17-Species Plant Identification (`Identify Plant`):** MobileNetV2 classifier with 224×224 RGB preprocessing (`[0, 255]` input to the model's internal `Rescaling(1/127.5, offset=-1)` layer), Top-3 confidence display, and prediction uncertainty feedback.
- **17-Species Visual Encyclopedia (`Plant Information`):** Detailed profiles in `plants.json`, optional cultivar enrichment in `data/species_enrichment.json`, four-part morphology breakdowns (Leaf, Flower, Stem, Fruit) backed by `assets/species/`, `assets/species_parts/`, and `assets/varieties/`.
- **Global Plant Search (`Global Plant Search`):** Read-only lookup for plants beyond the 17-species classifier using GBIF, Wikipedia, and Kew POWO reference links.
- **Left-Edge Semicircular Radial Navigation:** Anchored 5-route semicircular floating menu (`Home`, `Identify Plant`, `Plant Information`, `Global Plant Search`, `About Project`) designed for desktop and mobile.
- **Global Floating Botanical AI Assistant:** Persistent context-aware assistant powered by `plants.json` with keyless deterministic retrieval fallback and optional Groq free-tier synthesis (`GROQ_API_KEY` environment variable).

## Requirements

- **Python:** `3.10` – `3.13` (tested on `Python 3.13`)
- **Dependencies:** listed in [requirements.txt](requirements.txt) (`streamlit>=1.40.0`, `tensorflow>=2.18.0`, `pillow>=10.0.0`, `numpy>=1.26.0`, `python-dotenv>=1.0.0`, `groq>=0.13.0`, `httpx>=0.27.0`)

## Installation & Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/Deekshith-Codes/PhytoVision.git
   cd PhytoVision
   ```
2. Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
   *(On macOS/Linux: `source .venv/bin/activate`)*
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. *(Optional)* Enable Groq synthesis for the floating Botanical AI Assistant by creating a local `.env` file in the project root (never commit `.env` to Git):
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```
   Without `GROQ_API_KEY`, the chatbot automatically operates in verified keyless retrieval mode grounded in `plants.json`.

## Model Files

`model_utils.py` resolves the model checkpoint and 17-class label file with automatic fallback:

1. **Primary (local root `models/`):** Used automatically whenever present locally:
   - `models/phytovision_17species_final.keras`
   - `models/class_names_17.txt`
2. **Automatic Fallback (Streamlit Cloud / fresh clones):** Because root `/models/` is gitignored, deployments automatically fall back to the committed compatible Stage 8H checkpoint and identical 17-class labels:
   - `submission_app/models/stage8h_best_model.keras`
   - `submission_app/models/class_names_17.txt`

Both checkpoints use identical 224×224 RGB preprocessing (`[0, 255]` input to the internal `Rescaling(1/127.5, offset=-1)` layer) and identical 17-class ordering.

## Launch Application

```bash
streamlit run app.py
```
Or on Windows using the virtual environment directly:
```powershell
.\.venv\Scripts\streamlit.exe run app.py
```

*(To launch the preserved submission snapshot instead: `.\.venv\Scripts\streamlit.exe run submission_app\app.py`.)*

## Runtime Structure

- `app.py` — Main Streamlit entry point
- `model_utils.py` — Model loading, 224×224 RGB preprocessing, softmax uncertainty, and botanical lookup helpers
- `pages_app/` — `home.py`, `identify.py`, `plant_info.py`, `plant_search.py`, `about.py`
- `ui/` — `styles.py`, `radial_nav.py`, `sidebar.py`, `components.py`, `floating_chat.py`
- `services/` — `botanical_chat.py`, `botanical_search.py`
- `plants.json` & `data/species_enrichment.json` — Verified botanical profiles and enrichment data for all 17 species
- `assets/` — Public species, plant-part, and fruit-variety photographs (`species/`, `species_parts/`, `varieties/`)
