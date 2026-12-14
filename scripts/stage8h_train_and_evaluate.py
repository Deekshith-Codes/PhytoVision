"""
PhytoVision - Stage 8H: Experimental Retraining Using dataset_stage8g
Saves all artifacts strictly inside experiments/stage8h/.
Never modifies any existing dataset, model, previous experiment, or Streamlit file.
"""
from __future__ import annotations

import csv
import json
import os
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
)

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("KERAS_HOME", str(Path(tempfile.gettempdir()) / "phytovision_keras"))
import tensorflow as tf  # noqa: E402
from tensorflow.keras import layers, models  # noqa: E402
from tensorflow.keras.applications import MobileNetV2  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from stage7a_pipeline import (  # noqa: E402
    compute_class_weights,
    compute_source_and_part_sample_weights,
    create_stratified_grouped_splits,
)

CLASS_NAMES_PATH = ROOT / "models" / "class_names_17.txt"
ORIG_MODEL_PATH = ROOT / "models" / "phytovision_17species_final.keras"
STAGE7C_MODEL_PATH = ROOT / "experiments" / "stage7c" / "best_model.keras"
STAGE7F_MODEL_PATH = ROOT / "experiments" / "stage7f" / "best_model.keras"
STAGE8D_MODEL_PATH = ROOT / "experiments" / "stage8d" / "best_model.keras"

STAGE8G_DIR = ROOT / "dataset_stage8g"
STAGE8G_MANIFEST = STAGE8G_DIR / "dataset_manifest.csv"

# For contamination audit on Stage 8G test split
INVENTORY_PATH = ROOT / "reports" / "stage4_clean" / "clean_dataset_inventory.csv"
CONFLICTS_PATH = ROOT / "reports" / "stage4_clean" / "cross_species_conflicts.csv"
STAGE7E_MANIFEST = ROOT / "dataset_stage7e" / "dataset_manifest.csv"
STAGE8C_MANIFEST = ROOT / "dataset_stage8c" / "dataset_manifest.csv"

EVAL_189_MANIFEST = ROOT / "reports" / "stage6a_external_eval" / "evaluation_image_manifest.csv"
INCOMING_189_DIR = ROOT / "dataset_incoming"
EVAL_85_MANIFEST = ROOT / "dataset_external_stage8a" / "verified_external_manifest.csv"
EXT_85_DIR = ROOT / "dataset_external_stage8a"

OUT_DIR = ROOT / "experiments" / "stage8h"

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32
SEED = 42
PHASE1_EPOCHS = 8
PHASE2_EPOCHS = 10
PATIENCE = 4
PHASE2_LR = 1.5e-5


class Logger:
    def __init__(self, log_path: Path) -> None:
        self.log_path = log_path
        self.lines: List[str] = []

    def log(self, msg: str) -> None:
        print(msg, flush=True)
        self.lines.append(msg)

    def save(self) -> None:
        self.log_path.write_text("\n".join(self.lines) + "\n", encoding="utf-8")


def make_tf_dataset(
    paths: List[str],
    labels: List[int],
    weights: np.ndarray | None = None,
    shuffle: bool = False,
) -> tf.data.Dataset:
    def _load(path: tf.Tensor, label: tf.Tensor, weight: tf.Tensor | None = None):
        raw = tf.io.read_file(path)
        img = tf.image.decode_image(raw, channels=3, expand_animations=False)
        img.set_shape([None, None, 3])
        img = tf.image.resize(img, IMAGE_SIZE)
        img = tf.cast(img, tf.float32)
        if weight is not None:
            return img, label, weight
        return img, label

    if weights is not None:
        ds = tf.data.Dataset.from_tensor_slices((paths, labels, weights.astype(np.float32)))
        if shuffle:
            ds = ds.shuffle(buffer_size=len(paths), seed=SEED, reshuffle_each_iteration=True)
        ds = ds.map(lambda p, l, w: _load(p, l, w), num_parallel_calls=tf.data.AUTOTUNE)
    else:
        ds = tf.data.Dataset.from_tensor_slices((paths, labels))
        ds = ds.map(lambda p, l: _load(p, l), num_parallel_calls=tf.data.AUTOTUNE)

    return ds.batch(BATCH_SIZE).prefetch(tf.data.AUTOTUNE)


class MacroF1Tracker(tf.keras.callbacks.Callback):
    def __init__(
        self,
        val_ds: tf.data.Dataset,
        y_val: np.ndarray,
        best_model_path: Path,
        phase_name: str,
        logger: Logger,
        patience: int = 4,
        best_so_far: float = -1.0,
    ) -> None:
        super().__init__()
        self.val_ds = val_ds
        self.y_val = y_val
        self.best_model_path = best_model_path
        self.phase_name = phase_name
        self.logger = logger
        self.patience = patience
        self.best_macro_f1 = best_so_far
        self.best_epoch = -1
        self.wait = 0
        self.history_rows: List[Dict[str, Any]] = []

    def on_epoch_end(self, epoch: int, logs: Dict[str, Any] | None = None) -> None:
        logs = logs or {}
        probs = self.model.predict(self.val_ds, verbose=0)
        preds = np.argmax(probs, axis=1)
        macro_f1 = float(f1_score(self.y_val, preds, labels=list(range(17)), average="macro", zero_division=0))

        row = {
            "phase": self.phase_name,
            "epoch": epoch + 1,
            "train_loss": round(float(logs.get("loss", 0.0)), 4),
            "train_accuracy": round(float(logs.get("accuracy", 0.0)), 4),
            "val_loss": round(float(logs.get("val_loss", 0.0)), 4),
            "val_accuracy": round(float(logs.get("val_accuracy", 0.0)), 4),
            "val_macro_f1": round(macro_f1, 4),
        }
        self.history_rows.append(row)
        self.logger.log(
            f"[{self.phase_name}] Epoch {epoch + 1}: "
            f"loss={row['train_loss']:.4f}, acc={row['train_accuracy']:.4f}, "
            f"val_loss={row['val_loss']:.4f}, val_acc={row['val_accuracy']:.4f}, "
            f"val_macro_f1={row['val_macro_f1']:.4f}"
        )

        if macro_f1 > self.best_macro_f1:
            self.best_macro_f1 = macro_f1
            self.best_epoch = epoch + 1
            self.wait = 0
            self.model.save(str(self.best_model_path))
        else:
            self.wait += 1
            if self.wait >= self.patience:
                self.logger.log(
                    f"[{self.phase_name}] Early stopping at epoch {epoch + 1} "
                    f"(best val_macro_f1={self.best_macro_f1:.4f})."
                )
                self.model.stop_training = True


def build_stage8h_model(num_classes: int = 17) -> Tuple[tf.keras.Model, tf.keras.Model]:
    inputs = layers.Input(shape=(IMAGE_SIZE[0], IMAGE_SIZE[1], 3), dtype=tf.float32)
    aug = tf.keras.Sequential(
        [
            layers.RandomFlip("horizontal_and_vertical"),
            layers.RandomRotation(0.15),
            layers.RandomZoom(0.15),
            layers.RandomContrast(0.15),
        ],
        name="field_augmentation",
    )
    x = aug(inputs)
    x = layers.Rescaling(1.0 / 127.5, offset=-1.0, name="mobilenetv2_rescale")(x)
    backbone = MobileNetV2(
        input_shape=(IMAGE_SIZE[0], IMAGE_SIZE[1], 3),
        include_top=False,
        weights="imagenet",
    )
    backbone.trainable = False

    x = backbone(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.3)(x)
    outputs = layers.Dense(num_classes, activation="softmax", dtype=tf.float32)(x)
    model = models.Model(inputs, outputs, name="phytovision_stage8h_mobilenetv2")
    return model, backbone


def evaluate_predictions(
    probs: np.ndarray,
    y_true: np.ndarray,
    class_names: List[str],
) -> Dict[str, Any]:
    y_pred = np.argmax(probs, axis=1)
    top3_idx = np.argsort(probs, axis=1)[:, -3:][:, ::-1]
    top1_acc = float(np.mean(y_pred == y_true))
    top3_acc = float(np.mean([y_true[i] in top3_idx[i] for i in range(len(y_true))]))
    macro_f1 = float(f1_score(y_true, y_pred, labels=list(range(17)), average="macro", zero_division=0))
    weighted_f1 = float(f1_score(y_true, y_pred, labels=list(range(17)), average="weighted", zero_division=0))
    prec, rec, f1, sup = precision_recall_fscore_support(y_true, y_pred, labels=list(range(17)), zero_division=0)
    cm = confusion_matrix(y_true, y_pred, labels=list(range(17)))
    rep_txt = classification_report(y_true, y_pred, labels=list(range(17)), target_names=class_names, zero_division=0)
    per_class = [
        {
            "species": class_names[i],
            "support": int(sup[i]),
            "correct": int(cm[i, i]),
            "accuracy": round(float(cm[i, i] / sup[i]), 4) if sup[i] > 0 else 0.0,
            "precision": round(float(prec[i]), 4),
            "recall": round(float(rec[i]), 4),
            "f1_score": round(float(f1[i]), 4),
        }
        for i in range(17)
    ]
    return {
        "top1_accuracy": round(top1_acc, 4),
        "top3_accuracy": round(top3_acc, 4),
        "macro_f1": round(macro_f1, 4),
        "weighted_f1": round(weighted_f1, 4),
        "confusion_matrix": cm,
        "classification_report_txt": rep_txt,
        "per_class": per_class,
        "preds": y_pred,
    }


def part_breakdown(preds: np.ndarray, y_true: np.ndarray, parts: List[str], part_names: List[str]) -> List[Dict[str, Any]]:
    out = []
    for pt in part_names:
        idxs = [i for i, p in enumerate(parts) if p == pt]
        corr = sum(1 for i in idxs if preds[i] == y_true[i])
        out.append({
            "plant_part": pt,
            "samples": len(idxs),
            "correct": corr,
            "accuracy": round(corr / len(idxs), 4) if idxs else None,
        })
    return out


def write_csv(path: Path, fieldnames: List[str], rows: List[Dict[str, Any]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    t_start = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    logger = Logger(OUT_DIR / "training_log.txt")
    tf.keras.utils.set_random_seed(SEED)

    # 1. Pre-training audit & matrices
    class_names = [c.strip() for c in CLASS_NAMES_PATH.read_text(encoding="utf-8").splitlines() if c.strip()]
    assert len(class_names) == 17
    class_to_idx = {c: i for i, c in enumerate(class_names)}
    (OUT_DIR / "class_names_17.txt").write_text("\n".join(class_names) + "\n", encoding="utf-8")

    with STAGE8G_MANIFEST.open("r", encoding="utf-8") as f:
        s8g_rows = list(csv.DictReader(f))
    tr_rows = [r for r in s8g_rows if r["split"] == "train"]
    va_rows = [r for r in s8g_rows if r["split"] == "validation"]
    te_rows = [r for r in s8g_rows if r["split"] == "test"]

    assert len(s8g_rows) == 15037, f"Expected 15037, got {len(s8g_rows)}"
    assert len(tr_rows) == 10741 and len(va_rows) == 2148 and len(te_rows) == 2148
    part_all = Counter(r["verified_part"] for r in s8g_rows)
    assert part_all == Counter({"Leaf": 162, "Flower": 90, "Stem": 65, "Fruit": 34, "Unknown": 14686}), dict(part_all)

    for r in s8g_rows:
        assert (STAGE8G_DIR / r["stage8g_rel_path"]).exists(), f"Missing {r['stage8g_rel_path']}"

    tr_cl, va_cl, te_cl = ({r["cluster_id"] for r in s} for s in (tr_rows, va_rows, te_rows))
    tr_sha, va_sha, te_sha = ({r["sha256"] for r in s} for s in (tr_rows, va_rows, te_rows))
    cluster_leak = len(tr_cl & va_cl) + len(tr_cl & te_cl) + len(va_cl & te_cl)
    sha_leak = len(tr_sha & va_sha) + len(tr_sha & te_sha) + len(va_sha & te_sha)
    assert cluster_leak == 0 and sha_leak == 0

    with EVAL_189_MANIFEST.open("r", encoding="utf-8") as f:
        rows_189 = list(csv.DictReader(f))
    with EVAL_85_MANIFEST.open("r", encoding="utf-8") as f:
        rows_85 = [r for r in csv.DictReader(f) if r["verification_status"] == "Verified"]
    s8g_fns = {Path(r["stage8g_rel_path"]).name for r in s8g_rows}
    ov_189 = len(s8g_fns & {r["filename"] for r in rows_189})
    ov_85 = len(s8g_fns & {r["filename"] for r in rows_85})
    assert ov_189 == 0 and ov_85 == 0

    sp_split_mat = [
        {
            "species": sp,
            "train": sum(1 for r in tr_rows if r["species"] == sp),
            "validation": sum(1 for r in va_rows if r["species"] == sp),
            "test": sum(1 for r in te_rows if r["species"] == sp),
            "total": sum(1 for r in s8g_rows if r["species"] == sp),
        }
        for sp in class_names
    ]
    write_csv(OUT_DIR / "species_by_split_matrix.csv", list(sp_split_mat[0].keys()), sp_split_mat)

    sp_part_mat = [
        {
            "species": sp,
            "Leaf": sum(1 for r in s8g_rows if r["species"] == sp and r["verified_part"] == "Leaf"),
            "Flower": sum(1 for r in s8g_rows if r["species"] == sp and r["verified_part"] == "Flower"),
            "Stem": sum(1 for r in s8g_rows if r["species"] == sp and r["verified_part"] == "Stem"),
            "Fruit": sum(1 for r in s8g_rows if r["species"] == sp and r["verified_part"] == "Fruit"),
            "Unknown": sum(1 for r in s8g_rows if r["species"] == sp and r["verified_part"] == "Unknown"),
        }
        for sp in class_names
    ]
    write_csv(OUT_DIR / "species_by_part_matrix.csv", list(sp_part_mat[0].keys()), sp_part_mat)

    pre_audit = {
        "total_images": len(s8g_rows),
        "splits": {"train": len(tr_rows), "validation": len(va_rows), "test": len(te_rows)},
        "classes_per_split": {"train": len({r["species"] for r in tr_rows}), "validation": len({r["species"] for r in va_rows}), "test": len({r["species"] for r in te_rows})},
        "part_counts": dict(part_all),
        "cluster_cross_split_leakage": cluster_leak,
        "sha256_cross_split_leakage": sha_leak,
        "external_189_overlap": ov_189,
        "external_85_overlap": ov_85,
    }
    (OUT_DIR / "pretraining_audit.json").write_text(json.dumps(pre_audit, indent=2), encoding="utf-8")
    logger.log(f"Stage 8G pre-training audit PASSED: total={len(s8g_rows)}, splits=10741/2148/2148, parts={dict(part_all)}")

    # 2. Sample weighting + audit
    y_tr = np.array([class_to_idx[r["species"]] for r in tr_rows], dtype=np.int32)
    y_va = np.array([class_to_idx[r["species"]] for r in va_rows], dtype=np.int32)
    y_te = np.array([class_to_idx[r["species"]] for r in te_rows], dtype=np.int32)

    cls_weights = compute_class_weights(y_tr.tolist(), num_classes=17, max_cap=5.0)
    raw_uncapped_w = compute_source_and_part_sample_weights(tr_rows, cls_weights, class_to_idx, max_combined_cap=9999.0)
    final_w = compute_source_and_part_sample_weights(tr_rows, cls_weights, class_to_idx, max_combined_cap=6.0)

    total_w = float(final_w.sum())
    top1pct_k = max(1, len(final_w) // 100)
    top1pct_share = 100.0 * float(np.sort(final_w)[-top1pct_k:].sum()) / total_w

    bd_rows: List[Dict[str, Any]] = []
    def _add_bd(gtype: str, gval: str, idxs: List[int]) -> None:
        ws = final_w[idxs]
        bd_rows.append({
            "group_type": gtype,
            "group_value": gval,
            "count": len(idxs),
            "mean_weight": round(float(ws.mean()), 4),
            "min_weight": round(float(ws.min()), 4),
            "max_weight": round(float(ws.max()), 4),
            "weight_share_pct": round(100.0 * float(ws.sum()) / total_w, 2),
        })
    for sp in class_names:
        _add_bd("species", sp, [i for i, r in enumerate(tr_rows) if r["species"] == sp])
    for src in sorted({r["source"] for r in tr_rows}):
        _add_bd("source", src, [i for i, r in enumerate(tr_rows) if r["source"] == src])
    _add_bd("part_group", "Verified_Part", [i for i, r in enumerate(tr_rows) if r["verified_part"] != "Unknown"])
    _add_bd("part_group", "Unknown_Part_Neutral", [i for i, r in enumerate(tr_rows) if r["verified_part"] == "Unknown"])
    write_csv(OUT_DIR / "sample_weight_audit_breakdown.csv", list(bd_rows[0].keys()), bd_rows)

    weight_audit = {
        "uncapped": {"min": round(float(raw_uncapped_w.min()), 4), "median": round(float(np.median(raw_uncapped_w)), 4), "mean": round(float(raw_uncapped_w.mean()), 4), "p95": round(float(np.percentile(raw_uncapped_w, 95)), 4), "max": round(float(raw_uncapped_w.max()), 4)},
        "capped_6x_normalized": {
            "min": round(float(final_w.min()), 4),
            "median": round(float(np.median(final_w)), 4),
            "mean": round(float(final_w.mean()), 4),
            "p95": round(float(np.percentile(final_w, 95)), 4),
            "max": round(float(final_w.max()), 4),
            "max_single_sample_share_pct": round(100.0 * float(final_w.max()) / total_w, 4),
            "top_1pct_samples_share_pct": round(top1pct_share, 2),
        },
    }
    (OUT_DIR / "sample_weight_audit.json").write_text(json.dumps(weight_audit, indent=2), encoding="utf-8")

    # 3. Train Phase 1 + Phase 2
    tr_paths = [str(STAGE8G_DIR / r["stage8g_rel_path"]) for r in tr_rows]
    va_paths = [str(STAGE8G_DIR / r["stage8g_rel_path"]) for r in va_rows]
    te_paths = [str(STAGE8G_DIR / r["stage8g_rel_path"]) for r in te_rows]

    train_ds = make_tf_dataset(tr_paths, y_tr.tolist(), weights=final_w, shuffle=True)
    val_ds = make_tf_dataset(va_paths, y_va.tolist(), shuffle=False)
    test_ds = make_tf_dataset(te_paths, y_te.tolist(), shuffle=False)

    best_model_path = OUT_DIR / "best_model.keras"
    final_model_path = OUT_DIR / "final_model.keras"
    model, backbone = build_stage8h_model(num_classes=17)
    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3), loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    cb1 = MacroF1Tracker(val_ds, y_va, best_model_path, "Phase1_Head", logger, patience=PATIENCE)
    logger.log("Starting Phase 1 (Feature Extraction, lr=1e-3)...")
    model.fit(train_ds, validation_data=val_ds, epochs=PHASE1_EPOCHS, callbacks=[cb1], verbose=0)
    phase1_best_f1 = cb1.best_macro_f1

    backbone.trainable = True
    for layer in backbone.layers[:-40]:
        layer.trainable = False
    for layer in backbone.layers:
        if isinstance(layer, tf.keras.layers.BatchNormalization):
            layer.trainable = False

    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=PHASE2_LR), loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    cb2 = MacroF1Tracker(val_ds, y_va, best_model_path, "Phase2_FineTune", logger, patience=PATIENCE, best_so_far=phase1_best_f1)
    logger.log(f"Starting Phase 2 (Fine-Tuning upper 40 layers, BatchNorm frozen, lr={PHASE2_LR})...")
    model.fit(train_ds, validation_data=val_ds, epochs=PHASE2_EPOCHS, callbacks=[cb2], verbose=0)

    model.save(str(final_model_path))
    all_history = cb1.history_rows + cb2.history_rows
    write_csv(OUT_DIR / "training_history.csv", list(all_history[0].keys()), all_history)
    best_row = max(all_history, key=lambda r: r["val_macro_f1"])
    phase2_improved = cb2.best_macro_f1 > phase1_best_f1
    logger.log(f"Best checkpoint: {best_row['phase']} Epoch {best_row['epoch']} (val_macro_f1={best_row['val_macro_f1']:.4f}, phase2_improved={phase2_improved})")

    # 4. Contamination audit on Stage 8G test split
    with INVENTORY_PATH.open("r", encoding="utf-8") as f:
        inv_rows = list(csv.DictReader(f))
    with CONFLICTS_PATH.open("r", encoding="utf-8") as f:
        conf_orig = {r["orig_rel_path"].strip() for r in csv.DictReader(f)}
    s7c_pool = [r for r in inv_rows if r["orig_rel_path"].strip() not in conf_orig and r["dhash"].strip() != "0000000000000000"]
    s7c_tr, s7c_va, _ = create_stratified_grouped_splits(s7c_pool, n_splits=7, seed=SEED)
    s7c_seen = {r["clean_sha256"] for r in s7c_tr + s7c_va}
    orig_seen = {r["clean_sha256"] for r in inv_rows if r["orig_rel_path"].startswith("train/") or r["orig_rel_path"].startswith("validation/")}
    with STAGE7E_MANIFEST.open("r", encoding="utf-8") as f:
        s7f_seen = {r["sha256"] for r in csv.DictReader(f) if r["split"] in ("train", "validation")}
    with STAGE8C_MANIFEST.open("r", encoding="utf-8") as f:
        s8d_seen = {r["sha256"] for r in csv.DictReader(f) if r["split"] in ("train", "validation")}

    te_shas = [r["sha256"] for r in te_rows]
    contam = {
        "stage8g_test_total": len(te_rows),
        "original_seen": sum(1 for s in te_shas if s in orig_seen),
        "stage7c_seen": sum(1 for s in te_shas if s in s7c_seen),
        "stage7f_seen": sum(1 for s in te_shas if s in s7f_seen),
        "stage8d_seen": sum(1 for s in te_shas if s in s8d_seen),
        "stage8h_seen": 0,
    }

    # 5. Evaluate Stage 8H and prior models on Stage 8G internal test split
    m_8h = tf.keras.models.load_model(str(best_model_path))
    m_8d = tf.keras.models.load_model(str(STAGE8D_MODEL_PATH))
    m_7f = tf.keras.models.load_model(str(STAGE7F_MODEL_PATH))
    m_7c = tf.keras.models.load_model(str(STAGE7C_MODEL_PATH))
    m_orig = tf.keras.models.load_model(str(ORIG_MODEL_PATH))

    te_8h = evaluate_predictions(m_8h.predict(test_ds, verbose=0), y_te, class_names)
    te_8d = evaluate_predictions(m_8d.predict(test_ds, verbose=0), y_te, class_names)
    te_7f = evaluate_predictions(m_7f.predict(test_ds, verbose=0), y_te, class_names)
    te_7c = evaluate_predictions(m_7c.predict(test_ds, verbose=0), y_te, class_names)
    te_orig = evaluate_predictions(m_orig.predict(test_ds, verbose=0), y_te, class_names)

    te_parts = [r["verified_part"] for r in te_rows]
    te_part_8h = part_breakdown(te_8h["preds"], y_te, te_parts, ["Leaf", "Flower", "Stem", "Fruit", "Unknown"])
    write_csv(OUT_DIR / "internal_test_per_part.csv", list(te_part_8h[0].keys()), te_part_8h)
    with (OUT_DIR / "internal_test_confusion_matrix.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Actual \\ Predicted"] + class_names)
        for i, cname in enumerate(class_names):
            w.writerow([cname] + [int(v) for v in te_8h["confusion_matrix"][i]])
    (OUT_DIR / "internal_test_classification_report.txt").write_text(te_8h["classification_report_txt"], encoding="utf-8")
    write_csv(OUT_DIR / "internal_test_per_class_metrics.csv", list(te_8h["per_class"][0].keys()), te_8h["per_class"])

    # 6. Descriptive evaluation on frozen 189 iNat & 85 Wikimedia benchmarks
    def _load_ext(rows: List[Dict[str, Any]], base_dir: Path, rel_k: str, sp_k: str, pt_k: str):
        imgs, ys, pts = [], [], []
        for r in rows:
            with Image.open(base_dir / r[rel_k]) as im:
                imgs.append(np.array(im.convert("RGB").resize(IMAGE_SIZE), dtype=np.float32))
            ys.append(class_to_idx[r[sp_k]])
            pts.append(r[pt_k])
        return np.stack(imgs, axis=0), np.array(ys, dtype=np.int32), pts

    X_189, y_189, pts_189 = _load_ext(rows_189, INCOMING_189_DIR, "incoming_rel_path", "actual_species", "plant_part")
    X_85, y_85, pts_85 = _load_ext(rows_85, EXT_85_DIR, "rel_path", "species", "plant_part")

    ext_results: Dict[str, Any] = {
        "benchmark_caveat": "189 iNaturalist and 85 Wikimedia are previously consulted benchmarks, not fresh blind final tests.",
        "inat_189": {},
        "wikimedia_85": {},
    }
    per_sp_ext_rows: List[Dict[str, Any]] = []
    per_pt_ext_rows: List[Dict[str, Any]] = []

    for bname, X_b, y_b, pts_b in [("inat_189", X_189, y_189, pts_189), ("wikimedia_85", X_85, y_85, pts_85)]:
        for mname, mdl in [("original", m_orig), ("stage7c", m_7c), ("stage7f", m_7f), ("stage8d", m_8d), ("stage8h", m_8h)]:
            ev = evaluate_predictions(mdl.predict(X_b, batch_size=BATCH_SIZE, verbose=0), y_b, class_names)
            pb = part_breakdown(ev["preds"], y_b, pts_b, ["Leaf", "Flower", "Stem", "Fruit"])
            ext_results[bname][mname] = {
                "top1_accuracy": ev["top1_accuracy"],
                "top3_accuracy": ev["top3_accuracy"],
                "macro_f1": ev["macro_f1"],
                "weighted_f1": ev["weighted_f1"],
                "per_part": pb,
            }
            if mname in ("stage7f", "stage8d", "stage8h"):
                for r in ev["per_class"]:
                    per_sp_ext_rows.append({"benchmark": bname, "model": mname, **r})
                for r in pb:
                    per_pt_ext_rows.append({"benchmark": bname, "model": mname, **r})

    (OUT_DIR / "external_eval_results.json").write_text(json.dumps(ext_results, indent=2), encoding="utf-8")
    write_csv(OUT_DIR / "external_eval_per_species.csv", list(per_sp_ext_rows[0].keys()), per_sp_ext_rows)
    write_csv(OUT_DIR / "external_eval_per_part.csv", list(per_pt_ext_rows[0].keys()), per_pt_ext_rows)

    cfg_out = {
        "seed": SEED,
        "image_size": list(IMAGE_SIZE),
        "batch_size": BATCH_SIZE,
        "phase1_epochs_max": PHASE1_EPOCHS,
        "phase2_epochs_max": PHASE2_EPOCHS,
        "phase2_lr": PHASE2_LR,
        "patience": PATIENCE,
        "phase1_best_val_macro_f1": round(phase1_best_f1, 4),
        "phase2_improved_over_phase1": phase2_improved,
        "best_epoch": best_row,
        "stage8g_test_contamination_audit": contam,
        "elapsed_seconds": round(time.perf_counter() - t_start, 2),
    }
    (OUT_DIR / "config.json").write_text(json.dumps(cfg_out, indent=2), encoding="utf-8")

    i189 = ext_results["inat_189"]
    w85 = ext_results["wikimedia_85"]
    rep = [
        "# PhytoVision – Stage 8H Experimental Retraining Final Report",
        "",
        "## 1. Dataset & Sample Weighting",
        "- **Dataset:** `dataset_stage8g/` (`15,037` images: Train=`10,741`, Val=`2,148`, Test=`2,148`, `17/17` classes).",
        f"- **Plant-Part Totals:** `Leaf=162`, `Flower=90`, `Stem=65`, `Fruit=34`, `Unknown=14,686` (neutral weight `1.0`).",
        f"- **Sample Weights (`6x` cap + normalized):** `min={weight_audit['capped_6x_normalized']['min']}`, `median={weight_audit['capped_6x_normalized']['median']}`, `mean=1.0`, `p95={weight_audit['capped_6x_normalized']['p95']}`, `max={weight_audit['capped_6x_normalized']['max']}`, `max_single_sample_share={weight_audit['capped_6x_normalized']['max_single_sample_share_pct']}%`, `top_1pct_share={weight_audit['capped_6x_normalized']['top_1pct_samples_share_pct']}%`.",
        f"- **Best Checkpoint:** `{best_row['phase']}` Epoch `{best_row['epoch']}` — `val_macro_f1={best_row['val_macro_f1']:.4f}`, `val_accuracy={best_row['val_accuracy']:.4f}` (`phase2_improved={phase2_improved}`).",
        "",
        "## 2. Stage 8G Internal Grouped Test Set (n = 2,148)",
        f"> **Contamination Disclosure:** Original saw `{contam['original_seen']}`, Stage 7C saw `{contam['stage7c_seen']}`, Stage 7F saw `{contam['stage7f_seen']}`, and Stage 8D saw `{contam['stage8d_seen']}` of the `2,148` test images during their train+val splits. Only **Stage 8H (`0/2148`)** is an uncontaminated holdout.",
        "",
        "| Model | Prior Exposure | Top-1 Acc | Top-3 Acc | Macro-F1 | Weighted-F1 |",
        "|---|---:|---:|---:|---:|---:|",
        f"| Original | {contam['original_seen']}/2148 | {te_orig['top1_accuracy']:.2%} | {te_orig['top3_accuracy']:.2%} | {te_orig['macro_f1']:.4f} | {te_orig['weighted_f1']:.4f} |",
        f"| Stage 7C | {contam['stage7c_seen']}/2148 | {te_7c['top1_accuracy']:.2%} | {te_7c['top3_accuracy']:.2%} | {te_7c['macro_f1']:.4f} | {te_7c['weighted_f1']:.4f} |",
        f"| Stage 7F | {contam['stage7f_seen']}/2148 | {te_7f['top1_accuracy']:.2%} | {te_7f['top3_accuracy']:.2%} | {te_7f['macro_f1']:.4f} | {te_7f['weighted_f1']:.4f} |",
        f"| Stage 8D | {contam['stage8d_seen']}/2148 | {te_8d['top1_accuracy']:.2%} | {te_8d['top3_accuracy']:.2%} | {te_8d['macro_f1']:.4f} | {te_8d['weighted_f1']:.4f} |",
        f"| **Stage 8H** | **0/2148 (clean)** | **{te_8h['top1_accuracy']:.2%}** | **{te_8h['top3_accuracy']:.2%}** | **{te_8h['macro_f1']:.4f}** | **{te_8h['weighted_f1']:.4f}** |",
        "",
        "## 3. Descriptive External Benchmarks (Previously Consulted — Not Fresh Blind Tests)",
        "| Benchmark | Model | Top-1 Acc | Top-3 Acc | Macro-F1 | Weighted-F1 |",
        "|---|---|---:|---:|---:|---:|",
        f"| iNaturalist (n=189) | Original | {i189['original']['top1_accuracy']:.2%} | {i189['original']['top3_accuracy']:.2%} | {i189['original']['macro_f1']:.4f} | {i189['original']['weighted_f1']:.4f} |",
        f"| iNaturalist (n=189) | Stage 7C | {i189['stage7c']['top1_accuracy']:.2%} | {i189['stage7c']['top3_accuracy']:.2%} | {i189['stage7c']['macro_f1']:.4f} | {i189['stage7c']['weighted_f1']:.4f} |",
        f"| iNaturalist (n=189) | Stage 7F | {i189['stage7f']['top1_accuracy']:.2%} | {i189['stage7f']['top3_accuracy']:.2%} | {i189['stage7f']['macro_f1']:.4f} | {i189['stage7f']['weighted_f1']:.4f} |",
        f"| iNaturalist (n=189) | Stage 8D | {i189['stage8d']['top1_accuracy']:.2%} | {i189['stage8d']['top3_accuracy']:.2%} | {i189['stage8d']['macro_f1']:.4f} | {i189['stage8d']['weighted_f1']:.4f} |",
        f"| **iNaturalist (n=189)** | **Stage 8H** | **{i189['stage8h']['top1_accuracy']:.2%}** | **{i189['stage8h']['top3_accuracy']:.2%}** | **{i189['stage8h']['macro_f1']:.4f}** | **{i189['stage8h']['weighted_f1']:.4f}** |",
        f"| Wikimedia (n=85) | Original | {w85['original']['top1_accuracy']:.2%} | {w85['original']['top3_accuracy']:.2%} | {w85['original']['macro_f1']:.4f} | {w85['original']['weighted_f1']:.4f} |",
        f"| Wikimedia (n=85) | Stage 7C | {w85['stage7c']['top1_accuracy']:.2%} | {w85['stage7c']['top3_accuracy']:.2%} | {w85['stage7c']['macro_f1']:.4f} | {w85['stage7c']['weighted_f1']:.4f} |",
        f"| Wikimedia (n=85) | Stage 7F | {w85['stage7f']['top1_accuracy']:.2%} | {w85['stage7f']['top3_accuracy']:.2%} | {w85['stage7f']['macro_f1']:.4f} | {w85['stage7f']['weighted_f1']:.4f} |",
        f"| Wikimedia (n=85) | Stage 8D | {w85['stage8d']['top1_accuracy']:.2%} | {w85['stage8d']['top3_accuracy']:.2%} | {w85['stage8d']['macro_f1']:.4f} | {w85['stage8d']['weighted_f1']:.4f} |",
        f"| **Wikimedia (n=85)** | **Stage 8H** | **{w85['stage8h']['top1_accuracy']:.2%}** | **{w85['stage8h']['top3_accuracy']:.2%}** | **{w85['stage8h']['macro_f1']:.4f}** | **{w85['stage8h']['weighted_f1']:.4f}** |",
        "",
        "### Per-Part Breakdown (Stage 7F vs Stage 8D vs Stage 8H)",
        "| Benchmark | Part | Samples | Stage 7F | Stage 8D | Stage 8H |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for bname, bobj in [("iNat 189", i189), ("Wikimedia 85", w85)]:
        for p7f, p8d, p8h in zip(bobj["stage7f"]["per_part"], bobj["stage8d"]["per_part"], bobj["stage8h"]["per_part"]):
            rep.append(
                f"| {bname} | {p8h['plant_part']} | {p8h['samples']} | "
                f"{p7f['correct']}/{p7f['samples']} ({p7f['accuracy']:.2%}) | "
                f"{p8d['correct']}/{p8d['samples']} ({p8d['accuracy']:.2%}) | "
                f"**{p8h['correct']}/{p8h['samples']} ({p8h['accuracy']:.2%})** |"
            )

    (OUT_DIR / "final_report.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    logger.log(
        f"STAGE 8H COMPLETE! Test={te_8h['top1_accuracy']:.2%} (F1={te_8h['macro_f1']:.4f}) | "
        f"iNat189={i189['stage8h']['top1_accuracy']:.2%} (F1={i189['stage8h']['macro_f1']:.4f}) | "
        f"Wiki85={w85['stage8h']['top1_accuracy']:.2%} (F1={w85['stage8h']['macro_f1']:.4f})"
    )
    logger.save()


if __name__ == "__main__":
    main()
