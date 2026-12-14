"""
PhytoVision - Stage 9 Validation & Frozen 5-Model Blind Evaluation
Enforces all Stage 9 prerequisites before running frozen inference:
1. Verifies all 5 frozen model SHA-256 checksums.
2. Requires dual-reviewer verification in team_collection_manifest.csv (no Pending rows).
3. Requires complete, non-Uncertain decisions in duplicate_manual_review.csv.
4. Resolves intra-set duplicate/burst pairs (including INTRA_08-INTRA_10 Papaya cluster)
   via connected-component grouping so only 1 representative is kept per burst group.
5. Preserves strict historical SHA-256 and <=4-bit dHash exclusion rules; allows 5-8-bit
   suspicious pairs ONLY when explicitly resolved as 'Distinct photographs'.
Supports --validate-only to check prerequisites without running model predictions.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import tempfile
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Set

import numpy as np
from PIL import Image, ImageOps
from sklearn.metrics import confusion_matrix, f1_score

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("KERAS_HOME", str(Path(tempfile.gettempdir()) / "phytovision_keras"))

ROOT = Path(__file__).resolve().parents[1]
CLASS_NAMES_PATH = ROOT / "models" / "class_names_17.txt"
DATA_DIR = ROOT / "dataset_team_blind_stage9"
MANIFEST_PATH = DATA_DIR / "team_collection_manifest.csv"
SUBSET_REVIEW_PATH = DATA_DIR / "preliminary_subset_review.csv"
REPORTS_DIR = ROOT / "reports" / "stage9_blind_eval"
HIST_DIR = REPORTS_DIR / "historical_inventories"
FROZEN_JSON = REPORTS_DIR / "frozen_models_checksums.json"
DUP_REVIEW_CSV = REPORTS_DIR / "duplicate_manual_review.csv"

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32
N_BOOT = 2000
SEED = 42
NEAR_DUP_EXCL_BITS = 4
SUSPICIOUS_REVIEW_BITS = 8
ALLOWED_DUP_DECISIONS = {"Confirmed duplicate", "Same specimen / burst", "Distinct photographs"}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def dhash_img(im: Image.Image, hash_size: int = 8) -> str:
    gray = im.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
    arr = np.asarray(gray, dtype=np.int16)
    diff = arr[:, 1:] > arr[:, :-1]
    bits = 0
    for b in diff.flatten():
        bits = (bits << 1) | int(bool(b))
    return f"{bits:016x}"


def hamming_hex(h1: str, h2: str) -> int:
    return (int(h1, 16) ^ int(h2, 16)).bit_count()


def preprocess_like_submission_app(im: Image.Image) -> np.ndarray:
    """Exact parity with submission_app/model_utils.py preprocess_image()."""
    img = ImageOps.exif_transpose(im)
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        img = Image.alpha_composite(bg, rgba).convert("RGB")
    else:
        img = img.convert("RGB")
    img = img.resize(IMAGE_SIZE, Image.Resampling.BILINEAR)
    return np.array(img, dtype=np.float32)


def write_csv(path: Path, fieldnames: List[str], rows: List[Dict[str, Any]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def verify_frozen_checksums() -> Dict[str, Any]:
    frozen = json.loads(FROZEN_JSON.read_text(encoding="utf-8"))
    for mname, info in frozen.items():
        actual = sha256_bytes((ROOT / info["path"]).read_bytes())
        if actual != info["sha256"]:
            raise RuntimeError(f"BLOCKER: Frozen model checksum mismatch for {mname}!")
    return frozen


def load_manual_duplicate_resolutions(relevant_paths: Set[str] | None = None) -> tuple[Set[str], Set[str], Set[str]]:
    """
    Validate duplicate_manual_review.csv and resolve intra-set burst clusters as groups.
    When relevant_paths is provided (partial-subset mode), require decisions only for
    pairs touching relevant_paths; otherwise require all pairs to be resolved.
    Returns (hist_distinct_team_paths, hist_excluded_team_paths, intra_excluded_paths).
    """
    if not DUP_REVIEW_CSV.exists():
        raise RuntimeError(f"BLOCKER: Missing duplicate review file: {DUP_REVIEW_CSV}")
    with DUP_REVIEW_CSV.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    active_rows = (
        [r for r in rows if r["image_1"] in relevant_paths or r["image_2"] in relevant_paths]
        if relevant_paths is not None
        else rows
    )

    unresolved = [r["pair_id"] for r in active_rows if r["reviewer_decision"].strip() not in ALLOWED_DUP_DECISIONS]
    if unresolved:
        raise RuntimeError(
            f"BLOCKER: {len(unresolved)} relevant duplicate review row(s) are blank or Uncertain: {unresolved}"
        )

    for r in active_rows:
        r1 = (r.get("reviewer_1_decision") or "").strip()
        r2 = (r.get("reviewer_2_decision") or "").strip()
        if r1 and r2 and r1 != r2:
            raise RuntimeError(f"BLOCKER: Reviewer disagreement on {r['pair_id']} ({r1} vs {r2})")

    hist_distinct: Set[str] = set()
    hist_excluded: Set[str] = set()
    for r in active_rows:
        if r["pair_id"].startswith("HIST_"):
            if r["reviewer_decision"].strip() == "Distinct photographs":
                hist_distinct.add(r["image_1"])
            else:
                hist_excluded.add(r["image_1"])
    hist_distinct -= hist_excluded

    # Union-Find for INTRA_* pairs (resolves INTRA_08-INTRA_10 Papaya burst cluster as one group)
    parent: Dict[str, str] = {}

    def find(x: str) -> str:
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: str, b: str) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            # Keep lexicographically smallest path as representative
            if ra < rb:
                parent[rb] = ra
            else:
                parent[ra] = rb

    for r in active_rows:
        if r["pair_id"].startswith("INTRA_") and r["reviewer_decision"].strip() in {"Confirmed duplicate", "Same specimen / burst"}:
            union(r["image_1"], r["image_2"])

    groups: Dict[str, List[str]] = defaultdict(list)
    for node in list(parent.keys()):
        groups[find(node)].append(node)

    intra_excluded: Set[str] = set()
    for rep, members in groups.items():
        for m in sorted(members):
            if m != rep:
                intra_excluded.add(m)

    return hist_distinct, hist_excluded, intra_excluded


def bootstrap_ci(y_true: np.ndarray, preds: np.ndarray) -> Dict[str, Any]:
    rng = np.random.default_rng(SEED)
    n = len(y_true)
    labels = list(range(17))
    accs, f1s = [], []
    for _ in range(N_BOOT):
        idx = rng.integers(0, n, size=n)
        accs.append(float(np.mean(y_true[idx] == preds[idx])))
        f1s.append(float(f1_score(y_true[idx], preds[idx], labels=labels, average="macro", zero_division=0)))
    return {
        "top1_ci95": [round(float(np.percentile(accs, 2.5)), 4), round(float(np.percentile(accs, 97.5)), 4)],
        "macro_f1_ci95": [round(float(np.percentile(f1s, 2.5)), 4), round(float(np.percentile(f1s, 97.5)), 4)],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--validate-only", action="store_true", help="Verify all prerequisites without running inference.")
    parser.add_argument(
        "--allow-verified-subset",
        action="store_true",
        help="Permit Pending rows in the master manifest and evaluate only dual-reviewer-verified images from preliminary_subset_review.csv.",
    )
    args = parser.parse_args()

    # Gate 1: Verify all 5 frozen model checksums
    frozen = verify_frozen_checksums()
    class_names = [c.strip() for c in CLASS_NAMES_PATH.read_text(encoding="utf-8").splitlines() if c.strip()]
    valid_parts = {"Leaf", "Flower", "Stem", "Fruit"}

    # Gate 2: Validate manifest & dual-reviewer approvals
    if not MANIFEST_PATH.exists():
        raise RuntimeError(f"BLOCKER: Team manifest not found: {MANIFEST_PATH}")
    with MANIFEST_PATH.open("r", encoding="utf-8") as f:
        all_rows = list(csv.DictReader(f))

    selected_count = len(all_rows)
    if args.allow_verified_subset:
        if not SUBSET_REVIEW_PATH.exists():
            raise RuntimeError(f"BLOCKER: Subset review file not found: {SUBSET_REVIEW_PATH}")
        with SUBSET_REVIEW_PATH.open("r", encoding="utf-8") as f:
            subset_rows = list(csv.DictReader(f))
        selected_count = len(subset_rows)
        for sr in subset_rows:
            rel = sr.get("rel_path", "")
            if not rel or not (DATA_DIR / rel).is_file():
                raise RuntimeError(f"BLOCKER: Selected subset image path invalid or missing: {rel}")
            if sr.get("actual_species") not in class_names or sr.get("plant_part") not in valid_parts:
                raise RuntimeError(
                    f"BLOCKER: Selected subset image has invalid label: {rel} ({sr.get('actual_species')}, {sr.get('plant_part')})"
                )
        verified = [
            r for r in subset_rows
            if r.get("verification_status") == "Verified"
            and r.get("reviewer_1_status") == "Verified"
            and r.get("reviewer_2_status") == "Verified"
        ]
        if not verified:
            raise RuntimeError(
                f"BLOCKER: 0 / {selected_count} selected subset images in preliminary_subset_review.csv have dual-reviewer verification ('Verified' by both reviewers)."
            )
        relevant_paths: Set[str] | None = {r["rel_path"] for r in verified}
    else:
        pending_cnt = sum(1 for r in all_rows if r.get("verification_status") == "Pending")
        if pending_cnt > 0:
            raise RuntimeError(
                f"BLOCKER: {pending_cnt} / {len(all_rows)} rows in team_collection_manifest.csv are still 'Pending' dual-reviewer verification."
            )
        verified = [
            r for r in all_rows
            if r.get("verification_status") == "Verified"
            and r.get("reviewer_1_status") == "Verified"
            and r.get("reviewer_2_status") == "Verified"
        ]
        if not verified:
            raise RuntimeError("BLOCKER: No dual-verified ('Verified' by both reviewers) images found in team_collection_manifest.csv.")
        relevant_paths = None

    # Gate 3: Validate duplicate resolutions & resolve INTRA_08-INTRA_10 cluster as a group
    hist_distinct, hist_excluded, intra_excluded = load_manual_duplicate_resolutions(relevant_paths=relevant_paths)

    # Gate 4: Historical exposure checks (strict SHA-256 and <=4-bit dHash rules)
    model_names = ["original", "stage7c", "stage7f", "stage8d", "stage8h"]
    hist_inventories: Dict[str, Dict[str, Any]] = {}
    for mname in model_names:
        with (HIST_DIR / f"{mname}_train_val.csv").open("r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        hist_inventories[mname] = {
            "shas": {r["sha256"]: r["rel_path"] for r in rows if r["sha256"]},
            "dhashes": [(r["rel_path"], r["dhash"]) for r in rows if r["dhash"] and r["dhash"] != "0000000000000000"],
            "obs_ids": {r["obs_or_specimen_id"]: r["rel_path"] for r in rows if r["obs_or_specimen_id"]},
        }

    clean_records: List[Dict[str, Any]] = []
    suspicious_unresolved: List[Dict[str, Any]] = []
    exposed_count = 0
    team_shas: Set[str] = set()

    for r in verified:
        rel = r["rel_path"]
        if rel in intra_excluded or rel in hist_excluded:
            exposed_count += 1
            continue
        p = DATA_DIR / rel
        raw = p.read_bytes()
        sha = sha256_bytes(raw)
        with Image.open(io.BytesIO(raw)) as im:
            im_t = ImageOps.exif_transpose(im).convert("RGB")
            dh = dhash_img(im_t)
            arr = preprocess_like_submission_app(im)

        obs_id = (r.get("specimen_id") or "").strip()
        exposed_any = sha in team_shas
        team_shas.add(sha)

        for mname in model_names:
            inv = hist_inventories[mname]
            sha_hit = inv["shas"].get(sha, "")
            obs_hit = inv["obs_ids"].get(obs_id, "") if obs_id else ""
            min_dist = min((hamming_hex(dh, h_dh) for _, h_dh in inv["dhashes"]), default=64)
            if sha_hit or obs_hit or min_dist <= NEAR_DUP_EXCL_BITS:
                exposed_any = True
            elif min_dist <= SUSPICIOUS_REVIEW_BITS and rel not in hist_distinct:
                suspicious_unresolved.append({"team_rel_path": rel, "model": mname, "min_dhash_bits": min_dist})

        if exposed_any:
            exposed_count += 1
        else:
            clean_records.append({**r, "sha256": sha, "dhash": dh, "arr": arr})

    excluded_count = len(all_rows) - len(clean_records)
    print(
        f"COUNTS_SUMMARY total_master={len(all_rows)} selected={selected_count} "
        f"verified={len(verified)} exposed={exposed_count} "
        f"suspicious={len(suspicious_unresolved)} excluded={excluded_count} clean_eligible={len(clean_records)}"
    )

    if suspicious_unresolved:
        raise RuntimeError(f"BLOCKER: Unresolved suspicious historical pairs: {suspicious_unresolved}")

    if args.validate_only:
        print(f"VALIDATION_PASSED eligible_clean_images={len(clean_records)} checksums=5/5")
        return

    # Gate 5: Run frozen 5-model evaluation ONLY when not --validate-only and all gates passed
    import tensorflow as tf  # noqa: E402

    manifest_out = [{k: v for k, v in rec.items() if k != "arr"} for rec in clean_records]
    write_csv(REPORTS_DIR / "team_collected_image_manifest.csv", list(manifest_out[0].keys()), manifest_out)

    class_to_idx = {c: i for i, c in enumerate(class_names)}
    X = np.stack([rec["arr"] for rec in clean_records], axis=0)
    y_true = np.array([class_to_idx[rec["actual_species"]] for rec in clean_records], dtype=np.int32)
    pts = [rec["plant_part"] for rec in clean_records]

    sp_comp, pt_comp = [], []
    summary_md = ["# PhytoVision – Stage 9 Fresh Team-Collected Blind Evaluation Report\n"]
    if args.allow_verified_subset:
        summary_md.append("> [!NOTE]\n> **Preliminary Verified-Subset Evaluation (`--allow-verified-subset`):** Evaluates only dual-reviewer-verified images from `preliminary_subset_review.csv` across 5 species (Banana, Coconut, Guava, Mango, Papaya); not a full 17-species benchmark.\n")
    summary_md.append(
        f"- **Counts Summary:** Master=`{len(all_rows)}`, Selected=`{selected_count}`, Verified=`{len(verified)}`, "
        f"Exposed=`{exposed_count}`, Suspicious=`{len(suspicious_unresolved)}`, Excluded=`{excluded_count}`, "
        f"**Eligible Clean Unseen:** `{len(clean_records)}`\n"
    )
    summary_md.append("| Model | Top-1 Acc (95% CI) | Top-3 Acc | Macro-F1 (95% CI) | Weighted-F1 |")
    summary_md.append("|---|---:|---:|---:|---:|")

    for mname, minfo in frozen.items():
        mdl = tf.keras.models.load_model(str(ROOT / minfo["path"]))
        probs = mdl.predict(X, batch_size=BATCH_SIZE, verbose=0)
        preds = np.argmax(probs, axis=1)
        top3 = np.argsort(probs, axis=1)[:, -3:][:, ::-1]
        top1_acc = float(np.mean(preds == y_true))
        top3_acc = float(np.mean([y_true[i] in top3[i] for i in range(len(y_true))]))
        macro_f1 = float(f1_score(y_true, preds, labels=list(range(17)), average="macro", zero_division=0))
        weighted_f1 = float(f1_score(y_true, preds, labels=list(range(17)), average="weighted", zero_division=0))
        ci = bootstrap_ci(y_true, preds)
        summary_md.append(
            f"| {mname} | {top1_acc:.2%} ({ci['top1_ci95'][0]:.2%}–{ci['top1_ci95'][1]:.2%}) | "
            f"{top3_acc:.2%} | {macro_f1:.4f} ({ci['macro_f1_ci95'][0]:.4f}–{ci['macro_f1_ci95'][1]:.4f}) | {weighted_f1:.4f} |"
        )
        cm = confusion_matrix(y_true, preds, labels=list(range(17)))
        with (REPORTS_DIR / f"confusion_matrix_{mname}.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Actual \\ Predicted"] + class_names)
            for i, sp in enumerate(class_names):
                w.writerow([sp] + [int(v) for v in cm[i]])
        for i, sp in enumerate(class_names):
            m = (y_true == i)
            cnt = int(np.sum(m))
            corr = int(np.sum((preds == y_true) & m))
            sp_comp.append({"model": mname, "species": sp, "samples": cnt, "correct": corr, "accuracy": round(corr / cnt, 4) if cnt >= 5 else ("Insufficient (<5)" if cnt > 0 else "N/A")})
        for pt in ["Leaf", "Flower", "Stem", "Fruit"]:
            m = np.array([p == pt for p in pts])
            cnt = int(np.sum(m))
            corr = int(np.sum((preds == y_true) & m))
            pt_comp.append({"model": mname, "plant_part": pt, "samples": cnt, "correct": corr, "accuracy": round(corr / cnt, 4) if cnt >= 5 else ("Insufficient (<5)" if cnt > 0 else "N/A")})

    write_csv(REPORTS_DIR / "per_species_model_comparison.csv", list(sp_comp[0].keys()), sp_comp)
    write_csv(REPORTS_DIR / "per_part_model_comparison.csv", list(pt_comp[0].keys()), pt_comp)
    (REPORTS_DIR / "STAGE9_BLIND_EVAL_REPORT.md").write_text("\n".join(summary_md) + "\n", encoding="utf-8")
    print(f"STAGE9_EVAL_COMPLETE n={len(clean_records)}")


if __name__ == "__main__":
    main()
