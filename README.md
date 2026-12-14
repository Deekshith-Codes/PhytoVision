# PhytoVision AI — Plant Species Identification System

AI-based 17-species plant identification system using **MobileNetV2** (Stage 8H) and **Streamlit**.

## Quick Start (Submission App)
```powershell
.\.venv\Scripts\streamlit.exe run submission_app\app.py
```

## Key Directories & Documentation
- **`submission_app/`**: Standalone submission-ready Streamlit application using **Stage 8H** (`stage8h_best_model.keras`) with automatic fallback to `phytovision_17species_final.keras` and complete 17-species botanical knowledge (`submission_app/plants.json`, including `Banana`).
- **`docs/FINAL_PROJECT_REPORT.md`**: Complete 17-section final project report.
- **`docs/PRESENTATION_DEMO_GUIDE.md`**: Live demonstration and presentation guide.
- **`docs/FINAL_SUBMISSION_CHECKLIST.md`**: Submission readiness checklist and status.
- **`experiments/stage8h/`**: Stage 8H experimental training artifacts and evaluation reports (`92.69%` internal grouped test Top-1 on `n=2,148`; `49.21%` on `189` iNaturalist and `51.76%` on `85` Wikimedia previously consulted benchmarks).

# PhytoVision
