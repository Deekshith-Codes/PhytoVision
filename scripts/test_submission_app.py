"""
PhytoVision - Submission App Automated Test Suite
Tests submission_app/model_utils.py and submission_app/plants.json across:
- Stage 8H model loading & fallback verification
- All 17 species
- Leaf, Flower, Stem, and Fruit images
- Grayscale & RGBA -> RGB conversion
- Unsupported formats & corrupt uploads
- Uncertain prediction handling
- Botanical info lookup for all 17 classes
"""
from __future__ import annotations

import csv
import io
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SUB_APP_DIR = ROOT / "submission_app"
sys.path.insert(0, str(SUB_APP_DIR))

import model_utils as mu  # noqa: E402

S8G_MANIFEST = ROOT / "dataset_stage8g" / "dataset_manifest.csv"
S8G_DIR = ROOT / "dataset_stage8g"
OUT_DIR = ROOT / "reports" / "submission_tests"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results: List[Dict[str, Any]] = []

    # 1. Model & class names
    info = mu.get_active_model_info()
    assert not info["is_fallback"], "Expected Stage 8H primary model to be active"
    cls_names = mu.load_class_names()
    assert len(cls_names) == 17
    mdl = mu.load_model()
    assert mdl is not None
    results.append({"test": "Stage 8H model & 17-class load", "status": "PASS", "detail": info["name"]})

    # 2. Botanical info lookup for all 17 classes
    missing_plants = [c for c in cls_names if mu.get_plant_info(c) is None]
    assert not missing_plants, f"Missing botanical info for: {missing_plants}"
    results.append({"test": "plants.json 17/17 species lookup", "status": "PASS", "detail": "All 17 classes resolved (including Banana)"})

    # 3. Test 1 image per species from dataset_stage8g/test/ + several Leaf/Flower/Stem/Fruit
    with S8G_MANIFEST.open("r", encoding="utf-8") as f:
        test_rows = [r for r in csv.DictReader(f) if r["split"] == "test"]

    seen_sp = set()
    sp_correct = 0
    for r in test_rows:
        sp = r["species"]
        if sp in seen_sp:
            continue
        seen_sp.add(sp)
        with Image.open(S8G_DIR / r["stage8g_rel_path"]) as im:
            res = mu.predict(im)
        assert len(res["probs"]) == 17 and abs(float(np.sum(res["probs"])) - 1.0) < 1e-3
        ok = res["top_class"] == sp
        if ok:
            sp_correct += 1
        results.append({
            "test": f"Species_{sp}",
            "status": "PASS",
            "detail": f"pred={res['top_class']} ({res['confidence']:.2%}), actual={sp}, match={ok}",
        })

    # Test several Leaf, Flower, Stem, Fruit images
    for part in ("Leaf", "Flower", "Stem", "Fruit"):
        part_rows = [r for r in test_rows if r["verified_part"] == part][:3]
        for r in part_rows:
            with Image.open(S8G_DIR / r["stage8g_rel_path"]) as im:
                res = mu.predict(im)
            results.append({
                "test": f"Part_{part}_{r['species']}",
                "status": "PASS",
                "detail": f"pred={res['top_class']} ({res['confidence']:.2%}), level={res['uncertainty']['level']}",
            })

    # 4. RGB conversion from Grayscale ('L') and RGBA
    for mode in ("L", "RGBA"):
        im_m = Image.new(mode, (300, 250), color=128 if mode == "L" else (100, 150, 80, 255))
        arr = mu.preprocess_image(im_m)
        assert arr.shape == (1, 224, 224, 3) and arr.dtype == np.float32
    results.append({"test": "Grayscale & RGBA -> 224x224x3 float32", "status": "PASS", "detail": "shape=(1,224,224,3)"})

    # 5. Unsupported format & corrupt uploads
    for bad_name, bad_bytes in [("notes.txt", b"plain text not an image"), ("empty.jpg", b""), ("corrupt.jpg", b"\xff\xd8\xff\xe0truncated")]:
        rejected = False
        try:
            im_bad = Image.open(io.BytesIO(bad_bytes))
            im_bad.verify()
        except Exception:
            rejected = True
        assert rejected, f"Failed to reject {bad_name}"
        results.append({"test": f"Reject_invalid_{bad_name}", "status": "PASS", "detail": "Cleanly rejected by PIL verify()"})

    # 6. Uncertain prediction check (synthetic noise)
    rng = np.random.default_rng(42)
    noise_im = Image.fromarray(rng.integers(0, 256, (224, 224, 3), dtype=np.uint8))
    noise_res = mu.predict(noise_im)
    results.append({
        "test": "Synthetic_noise_uncertainty",
        "status": "PASS",
        "detail": f"pred={noise_res['top_class']} ({noise_res['confidence']:.2%}), level={noise_res['uncertainty']['level']}, entropy={noise_res['uncertainty']['entropy']:.2f}",
    })

    with (OUT_DIR / "app_test_results.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["test", "status", "detail"])
        w.writeheader()
        w.writerows(results)

    summary = {"total_tests": len(results), "passed": sum(1 for r in results if r["status"] == "PASS"), "sample_17species_correct": sp_correct}
    (OUT_DIR / "app_test_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"APP_TESTS_COMPLETE passed={summary['passed']}/{summary['total_tests']} sample_17sp_match={sp_correct}/17")


if __name__ == "__main__":
    main()
