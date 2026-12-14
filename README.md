# PhytoVision — AI Plant Identification System

AI-based 17-species plant identification and botanical information application built with **Python**, **Streamlit**, and **TensorFlow/Keras (MobileNetV2 Stage 8H)**.

## Requirements

- **Python:** `3.10` – `3.13` (tested on `Python 3.13`)
- **Dependencies:** listed in [requirements.txt](requirements.txt) (`streamlit>=1.40.0`, `tensorflow>=2.18.0`, `pillow>=10.0.0`, `numpy>=1.26.0`)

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

## Model Setup

The trained Stage 8H MobileNetV2 checkpoint (`22.14 MB`) and 17-class label file are included directly in the repository:
- `submission_app/models/stage8h_best_model.keras`
- `submission_app/models/class_names_17.txt`
- `submission_app/plants.json`

## Launch Application

```bash
streamlit run submission_app/app.py
```
Or on Windows using the virtual environment directly:
```powershell
.\.venv\Scripts\streamlit.exe run submission_app\app.py
```

## Runtime Structure

- `submission_app/app.py` — Streamlit entry point
- `submission_app/model_utils.py` — Model loading, 224×224 RGB preprocessing, softmax uncertainty, and `plants.json` lookup
- `submission_app/pages_app/` — `home.py`, `identify.py`, `plant_info.py`, `about.py`
- `submission_app/ui/` — `styles.py`, `sidebar.py`, `components.py`
- `submission_app/.streamlit/config.toml` — Streamlit light theme configuration
- `submission_app/models/` — Stage 8H Keras model and `class_names_17.txt`
- `submission_app/plants.json` — Botanical profiles for all 17 supported species
