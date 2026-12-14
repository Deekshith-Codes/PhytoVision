# PhytoVision AI — Final Submission Checklist (15 Dec 2026)

- [x] **Model Selection:** Stage 8H (`experiments/stage8h/best_model.keras`) integrated as primary model; Original (`models/phytovision_17species_final.keras`) preserved as fallback.
- [x] **Original Assets Preserved:** Original `app.py`, `model_utils.py`, `plants.json`, `models/`, `dataset*`, and `experiments/` untouched.
- [x] **Submission App (`submission_app/`):** Separate runnable copy created with Stage 8H integration, `224x224 RGB` preprocessing, Top-3 + uncertainty banners, Clear/Reset, and `KERAS_HOME` fallback.
- [x] **Botanical Knowledge (`submission_app/plants.json`):** Audited and updated with **Banana (`Musa acuminata`)** — **17 / 17** classes verified.
- [x] **Automated App Tests (`scripts/test_submission_app.py`):** **36 / 36** tests passed (`reports/submission_tests/app_test_results.csv`), covering all 17 species, Leaf/Flower/Stem/Fruit, invalid/corrupt uploads, and uncertainty behavior.
- [x] **Final Documentation:** `docs/FINAL_PROJECT_REPORT.md` (all 17 sections) and `docs/PRESENTATION_DEMO_GUIDE.md` completed with honest distinction between internal test and consulted external benchmarks.
- [ ] **Remaining Blocker (External to Code):** `dataset_team_blind_stage9/` currently has **0 physical team-captured photographs**. All scaffolding, SHA-256 locks, and 5-model historical exposure gates (`scripts/stage9_validate_and_evaluate.py`) are ready if the team captures photos before 15 Dec; otherwise, submit with the verified Stage 8G internal test (`92.69%`) and Stage 8H consulted external benchmark results (`49.21%` iNat / `51.76%` Wikimedia) and disclose Stage 9 as future work.
