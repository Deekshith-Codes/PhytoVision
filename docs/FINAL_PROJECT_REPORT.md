# PhytoVision AI — Final Project Report

**Submission Date:** 15 December 2026  
**Active Model:** Stage 8H MobileNetV2 (`experiments/stage8h/best_model.keras`)  
**Fallback Model:** Original Production MobileNetV2 (`models/phytovision_17species_final.keras`)

---

## 1. Project Abstract
PhytoVision AI is a deep-learning-based botanical species identification and knowledge-retrieval application built with TensorFlow/Keras (MobileNetV2) and Streamlit. It classifies photographs of 17 fruit, tree, and crop species (`Apple`, `Banana`, `Chikku`, `Coconut`, `Dragon_Fruit`, `Grapes`, `Guava`, `Jackfruit`, `Lemon`, `Mango`, `Neem`, `Orange`, `Papaya`, `Pineapple`, `Pomegranate`, `Strawberry`, and `Watermelon`) across multiple plant parts (`Leaf`, `Flower`, `Stem`, `Fruit`, and `Unknown`-part species shots) and pairs each prediction with uncertainty metrics and verified cultivation/ecological metadata (`plants.json`). Iterative data curation, duplicate removal, grouped splitting, and targeted multi-source foliage/stem collection improved uncontaminated internal grouped test accuracy to **92.69%** (`n = 2,148`) and raised previously consulted external benchmark Top-1 accuracy from **32.80% → 49.21%** on iNaturalist (`n = 189`) and **32.94% → 51.76%** on Wikimedia Commons (`n = 85`).

## 2. Problem Statement
Field plant identification is challenging when users capture non-fruit plant parts (leaves, flowers, or stems/twigs) under variable outdoor lighting and backgrounds. Models trained predominantly on harvested or studio fruit images fail to generalize to in-situ foliage and stems, and closed-set softmax classifiers can appear overconfident on ambiguous or out-of-distribution inputs.

## 3. Objectives
1. Curate a clean, deduplicated, observation-grouped dataset across 17 plant species without cross-split leakage.
2. Train and evaluate a lightweight MobileNetV2 classifier (`224 × 224` RGB) suitable for local CPU/web deployment.
3. Improve real-world foliage and flower recognition through targeted, visually verified multi-source data collection (`iNaturalist` + `Wikimedia Commons`).
4. Deliver a stable Streamlit web application (`submission_app/`) with strict input validation, top-3 confidence display, Shannon-entropy uncertainty warnings, and complete 17-species botanical metadata.

## 4. Existing System and Proposed System
- **Existing System (Original Baseline):** Trained on `dataset/` (`18,866` train+val images), heavily skewed toward harvested/studio fruit (`Unknown` plant part) with ungrouped splits and missing `Banana` metadata in `plants.json`. Achieved `32.80%` Top-1 on the 189-image iNaturalist benchmark (`19.61%` Leaf, `29.63%` Flower).
- **Proposed System (Stage 8H + `submission_app/`):** Trained on `dataset_stage8g/` (`15,037` deduplicated, `StratifiedGroupKFold`-grouped images) with inverse-frequency class, source, and verified plant-part weighting (`Unknown` retained at neutral `1.0` weight), two-phase MobileNetV2 training (`Phase 1` + conservative `lr=1.5e-5` `Phase 2`), complete 17/17 botanical records in `submission_app/plants.json`, and explicit uncertainty messaging.

## 5. Literature Review Summary
- **Transfer Learning with MobileNetV2 (Sandler et al., 2018):** Inverted residual blocks with linear bottlenecks and depthwise separable convolutions provide strong feature extraction at low parameter count (~2.2M–3.5M parameters), ideal for resource-constrained botanical apps.
- **Data-Centric Plant Identification (iNaturalist / PlantCLEF findings):** Visual domain shift (studio/harvested fruit vs. natural outdoor foliage), observation-level data leakage, and class/source imbalance are primary drivers of real-world generalization failure.
- **Closed-Set Calibration & Entropy Warnings:** Softmax outputs over $K$ classes remain normalized even on out-of-distribution inputs; combining top-1 probability, top-1/top-2 margin, and Shannon entropy provides transparent advisory uncertainty signals.

## 6. System Architecture
```
[User Image Upload (JPG/JPEG/PNG)]
        │
        ▼  PIL verify() + load() (rejects corrupt / non-image files)
[Preprocessing: RGB conversion -> 224x224 resize -> float32 [0, 255]]
        │
        ▼
[Stage 8H MobileNetV2 (.keras) with internal Rescaling(1/127.5, offset=-1)]
   (Fallback: models/phytovision_17species_final.keras)
        │
        ├──► Top-3 Species Probabilities (17 classes, class_names_17.txt)
        ├──► Uncertainty Assessment (Shannon Entropy, Margin, Top-1 Thresholds)
        └──► Botanical Knowledge Lookup (submission_app/plants.json, 17/17 species)
```

## 7. Dataset Description
- **Baseline Cleaned Pool (`dataset_clean/`):** `14,671` non-conflicting images after removing duplicates and `28` cross-species/blank-dHash conflicts.
- **Targeted Additions:** `197` verified Stage 7D (`iNaturalist`), `75` verified Stage 8B (`Wikimedia` + `iNaturalist`), and `94` verified Stage 8F (`55` `iNaturalist` + `39` `Wikimedia`) images, each individually visually verified via contact sheets.
- **Final Training/Eval Dataset (`dataset_stage8g/`):** **`15,037`** images (`train=10,741`, `validation=2,148`, `test=2,148`) across 17 species (`Leaf=162`, `Flower=90`, `Stem=65`, `Fruit=34`, `Unknown=14,686`). Zero SHA-256 or `cluster_id` leakage across splits, and zero overlap with external benchmarks (`189` iNaturalist, `85` Wikimedia).

## 8. MobileNetV2 Methodology
- **Class Names:** `models/class_names_17.txt` (`17` classes).
- **Backbone:** ImageNet-pretrained `MobileNetV2` (`include_top=False`, `224 × 224 × 3` RGB).
- **In-Model Augmentation & Rescaling:** `RandomFlip`, `RandomRotation(0.15)`, `RandomZoom(0.15)`, `RandomContrast(0.15)`, followed by `Rescaling(1/127.5, offset=-1)`.
- **Classification Head:** `GlobalAveragePooling2D` → `Dropout(0.3)` → `Dense(17, softmax)`.

## 9. Training Methodology
- **Sample Weighting:** Combined inverse-square-root class weights (capped at `5.0`), source balancing (`<= 2.5`), and verified plant-part weighting (`<= 2.0`, with `Unknown` set to neutral `1.0`), clipped at `6.0` pre-normalization and mean-normalized (`min=0.2245`, `median=0.4214`, `p95=6.2364`, `max=6.2364`, top-1% share `6.21%`).
- **Phase 1 (Feature Extraction):** Frozen backbone, `Adam(lr=1e-3)`, 8 epochs; best `val_macro_f1=0.7899` (Epoch 6).
- **Phase 2 (Fine-Tuning):** Upper 40 layers unfrozen with all `BatchNormalization` layers frozen, conservative `Adam(lr=1.5e-5)`, 10 epochs; best **`val_macro_f1=0.8221`**, `val_accuracy=0.9330` at Epoch 10 (`experiments/stage8h/best_model.keras`).

## 10. Performance Results
> **Important Distinction:** Internal grouped test results (`n = 2,148`) come from the `dataset_stage8g/test` split (mostly `Unknown`/fruit-heavy web images). The `189`-image iNaturalist and `85`-image Wikimedia Commons sets are **previously consulted external benchmarks** (not fresh blind final tests).

### Internal Grouped Test (`dataset_stage8g/test`, `n = 2,148`)
- **Stage 8H (`0/2,148` prior exposure — clean holdout):** **Top-1 `92.69%`**, **Top-3 `98.09%`**, **Macro-F1 `0.7916`**, **Weighted-F1 `0.9264`**.
- *(Note: Original `94.60%`, Stage 7C `92.13%`, Stage 7F `94.13%`, and Stage 8D `91.85%` were exposed to `1,788–1,812` of those `2,148` images during their respective train+val splits.)*

### Previously Consulted External Benchmarks
| Benchmark | Model | Top-1 Acc | Top-3 Acc | Macro-F1 | Weighted-F1 |
|---|---|---:|---:|---:|---:|
| iNaturalist (`n=189`) | Original | 32.80% | 60.32% | 0.3304 | 0.3272 |
| iNaturalist (`n=189`) | Stage 7C | 35.45% | 55.03% | 0.3554 | 0.3513 |
| iNaturalist (`n=189`) | Stage 7F | 42.86% | 67.72% | 0.4312 | 0.4301 |
| iNaturalist (`n=189`) | Stage 8D | 40.21% | 63.49% | 0.4022 | 0.3993 |
| **iNaturalist (`n=189`)** | **Stage 8H** | **49.21%** | **71.43%** | **0.4957** | **0.4947** |
| Wikimedia (`n=85`) | Original | 32.94% | 56.47% | 0.3023 | 0.3014 |
| Wikimedia (`n=85`) | Stage 7C | 32.94% | 60.00% | 0.3331 | 0.3244 |
| Wikimedia (`n=85`) | Stage 7F | 40.00% | 63.53% | 0.3815 | 0.3839 |
| Wikimedia (`n=85`) | Stage 8D | 41.18% | 71.76% | 0.3856 | 0.4093 |
| **Wikimedia (`n=85`)** | **Stage 8H** | **51.76%** | **70.59%** | **0.5152** | **0.5029** |

**External Per-Part Accuracy (Stage 8H):**
- **iNaturalist (`148` verified parts):** `Leaf` `20/51 (39.22%)`, `Flower` `19/27 (70.37%)`, `Stem` `0/8 (0.00%)`, `Fruit` `40/62 (64.52%)`.
- **Wikimedia (`82` verified parts):** `Leaf` `21/47 (44.68%)`, `Flower` `17/26 (65.38%)`, `Stem` `1/1 (100.00%)`, `Fruit` `4/8 (50.00%)`.

## 11. Confusion Matrix
Full 17×17 confusion matrix is stored in `experiments/stage8h/internal_test_confusion_matrix.csv`, with per-class metrics in `experiments/stage8h/internal_test_per_class_metrics.csv`. On external benchmarks, `Mango` and `Guava` remain the most frequent false-positive predictions on unfamiliar foliage/stems.

## 12. Module Descriptions (`submission_app/`)
- `submission_app/app.py`: Streamlit entry point configuring page layout, CSS, sidebar navigation, and 4-page routing (`Home`, `Identify Plant`, `Plant Information`, `About Project`).
- `submission_app/model_utils.py`: Loads Stage 8H (`experiments/stage8h/best_model.keras`) with fallback to `models/phytovision_17species_final.keras`, handles `224×224 RGB` preprocessing, computes top-3 probabilities + Shannon entropy/margin uncertainty, and queries `plants.json`.
- `submission_app/plants.json`: Structured botanical knowledge base covering all **17/17** species (including the newly added `Banana / Musa acuminata` record).
- `submission_app/pages_app/identify.py`: Upload validation (`PIL.Image.verify()`), image preview, Clear/Reset state management, uncertainty banner, top-3 chart, species confirmation, and botanical details.
- `submission_app/pages_app/plant_info.py`, `home.py`, `about.py`, `ui/`: Navigation, species encyclopedia browser, and project/model documentation views.

## 13. Testing Results
Automated test suite (`scripts/test_submission_app.py`) executed on `submission_app/`: **36 / 36 checks PASSED** (`reports/submission_tests/app_test_results.csv`):
- Stage 8H model & 17-class mapping loaded cleanly.
- `plants.json` resolved **17 / 17** classes (including `Banana`, `Chikku`, and `Dragon_Fruit`).
- Tested all 17 species (`15/17` matched on 1-per-species random test sample) plus 3 `Leaf`, 3 `Flower`, 3 `Stem`, and 3 `Fruit` images.
- Grayscale (`L`) and `RGBA` images converted cleanly to `(1, 224, 224, 3)` `float32`.
- Invalid/corrupt files (`notes.txt`, `empty.jpg`, truncated `corrupt.jpg`) cleanly rejected by `PIL.Image.verify()`.
- Synthetic noise image flagged a known closed-set limitation (`Apple` `86.36%`, `entropy=0.75`), confirming why the UI displays an explicit softmax disclaimer.

## 14. Limitations
1. **No Comprehensive Four-Part Generalization:** `Stem` accuracy on iNaturalist remains `0/8` (`n=8`), and `Leaf` accuracy is `39.22%–44.68%`; `97.67%` (`14,686 / 15,037`) of training images still have `Unknown` plant-part labels.
2. **Closed-Set Softmax Limitation:** Any out-of-distribution plant or non-plant object is still forced into one of the 17 trained classes.
3. **Stage 9 Team Blind Set Pending:** Physical team-captured smartphone photos (`dataset_team_blind_stage9/`) have not yet been collected, so true blind multi-part field evaluation remains pending.

## 15. Future Enhancements
- Collect `dataset_team_blind_stage9/` (340–680 genuine team-captured multi-part photos) and execute `scripts/stage9_validate_and_evaluate.py`.
- Expand verified `Stem` (leafy twigs/branches) and `Leaf` coverage to `>= 40` images per species-part cell across all 17 species.
- Add an explicit out-of-distribution (OOD) detector (e.g., energy score / cosine-similarity threshold on penultimate embeddings) to reject unsupported species.

## 16. Conclusion
PhytoVision AI delivers a stable, reproducible, well-documented 17-species plant identification platform powered by Stage 8H MobileNetV2 and Streamlit. While external flower (`65%–70%`) and leaf (`39%–45%`) recognition improved substantially over the original baseline (`+16.41` pts on iNaturalist, `+18.82` pts on Wikimedia), the system transparently communicates stem/foliage and closed-set limitations to users.

## 17. References
1. Sandler, M., Howard, A., Zhu, M., Zhmoginov, A., & Chen, L. C. (2018). *MobileNetV2: Inverted Residuals and Linear Bottlenecks*. CVPR.
2. iNaturalist Open Data & Research-Grade Observations (`https://www.inaturalist.org`).
3. Wikimedia Commons Botanical Media (`https://commons.wikimedia.org`).
4. Streamlit Documentation (`https://docs.streamlit.io`).
5. TensorFlow / Keras Documentation (`https://www.tensorflow.org`).
