# PhytoVision – Stage 9 Fresh Team-Collected Blind Evaluation Report

> [!NOTE]
> **Preliminary Verified-Subset Evaluation (`--allow-verified-subset`):** Evaluates only dual-reviewer-verified images from `preliminary_subset_review.csv` across 5 species (Banana, Coconut, Guava, Mango, Papaya); not a full 17-species benchmark.

- **Counts Summary:** Master=`301`, Selected=`70`, Verified=`70`, Exposed=`0`, Suspicious=`0`, Excluded=`231`, **Eligible Clean Unseen:** `70`

| Model | Top-1 Acc (95% CI) | Top-3 Acc | Macro-F1 (95% CI) | Weighted-F1 |
|---|---:|---:|---:|---:|
| original | 44.29% (32.86%–55.71%) | 78.57% | 0.1437 (0.1062–0.1763) | 0.4913 |
| stage7c | 48.57% (37.14%–60.00%) | 74.29% | 0.1457 (0.1115–0.1752) | 0.5187 |
| stage7f | 44.29% (32.86%–55.75%) | 80.00% | 0.1316 (0.0992–0.1617) | 0.4836 |
| stage8d | 45.71% (34.29%–57.14%) | 74.29% | 0.1465 (0.1084–0.1807) | 0.5311 |
| stage8h | 54.29% (42.86%–65.71%) | 71.43% | 0.1724 (0.1311–0.2060) | 0.6246 |
