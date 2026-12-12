"""
Generate Pakistani-localized synthetic datasets for:
1) Helmet / No-Helmet YOLO classification-detection
2) License-plate localization with PK plate textures (LHR, ICT, LEB, MN, …)
3) Labeled evaluation clips + ground-truth JSON for formal FYP metrics

Run from repo root or research/:
  python research/datasets/generate_pk_datasets.py
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RESEARCH = ROOT / "research"
DATA = RESEARCH / "datasets"
HELMET_DIR = DATA / "helmet_pk"
PLATE_DIR = DATA / "plate_pk"
EVAL_DIR = DATA / "eval_clips"
SEED = 2026

PK_PREFIXES = ["LHR", "LEB", "ICT", "ISB", "RWP", "FSD", "MN", "KHI", "PES", "QT"]


def ensure_dirs():
    for split in ("train", "val"):
        for d in (
            HELMET_DIR / "images" / split,
            HELMET_DIR / "labels" / split,
            PLATE_DIR / "images" / split,
            PLATE_DIR / "labels" / split,
        ):
            d.mkdir(parents=True, exist_ok=True)
    (EVAL_DIR / "videos").mkdir(parents=True, exist_ok=True)
    (EVAL_DIR / "annotations").mkdir(parents=True, exist_ok=True)


def road_background(w=640, h=480):
    img = np.zeros((h, w, 3), dtype=np.uint8)
    img[:] = (42, 42, 45)
    # asphalt noise
    noise = np.random.randint(-18, 18, (h, w, 3), dtype=np.int16)
    img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    # lane lines
    cv2.line(img, (w // 2, 0), (w // 2, h), (200, 200, 200), 2)
    for y in range(0, h, 40):
        cv2.line(img, (w // 2 - 4, y), (w // 2 - 4, y + 18), (220, 220, 220), 3)
    # sky strip
    img[: int(h * 0.28)] = (70, 55, 40)
    return img


def draw_motorcycle(img, x, y, scale=1.0, color=(30, 30, 200)):
    w, h = int(90 * scale), int(70 * scale)
    body = (x, y + int(25 * scale), x + w, y + h)
    cv2.rectangle(img, (body[0], body[1]), (body[2], body[3]), color, -1)
    cv2.circle(img, (x + int(18 * scale), y + h), int(12 * scale), (20, 20, 20), -1)
    cv2.circle(img, (x + w - int(18 * scale), y + h), int(12 * scale), (20, 20, 20), -1)
    return body


def draw_rider(img, bike_box, has_helmet=True):
    x1, y1, x2, y2 = bike_box
    cx = (x1 + x2) // 2
    head_r = max(8, (x2 - x1) // 7)
    head_y = y1 - head_r - 2
    torso_color = (40, 90, 160)
    cv2.rectangle(img, (cx - head_r, y1), (cx + head_r, y2 - 8), torso_color, -1)
    if has_helmet:
        # helmet dome
        cv2.circle(img, (cx, head_y), head_r + 2, (20, 20, 220), -1)
        cv2.ellipse(img, (cx, head_y + 2), (head_r + 2, head_r // 2), 0, 0, 180, (10, 10, 120), -1)
    else:
        # bare head
        cv2.circle(img, (cx, head_y), head_r, (180, 160, 140), -1)
        cv2.circle(img, (cx - head_r // 3, head_y - 1), 2, (20, 20, 20), -1)
        cv2.circle(img, (cx + head_r // 3, head_y - 1), 2, (20, 20, 20), -1)
    # YOLO box around rider head / helmet region
    hx1 = max(0, cx - head_r - 4)
    hy1 = max(0, head_y - head_r - 4)
    hx2 = min(img.shape[1] - 1, cx + head_r + 4)
    hy2 = min(img.shape[0] - 1, head_y + head_r + 8)
    return (hx1, hy1, hx2, hy2), has_helmet


def draw_pk_plate(img, x, y, text="LHR-1234", scale=1.0):
    # Pakistan plates: green band + white field (simplified)
    pw, ph = int(120 * scale), int(36 * scale)
    x2, y2 = x + pw, y + ph
    cv2.rectangle(img, (x, y), (x2, y2), (245, 245, 245), -1)
    cv2.rectangle(img, (x, y), (x + int(18 * scale), y2), (40, 160, 60), -1)
    cv2.rectangle(img, (x, y), (x2, y2), (20, 20, 20), 2)
    font = cv2.FONT_HERSHEY_SIMPLEX
    fs = 0.45 * scale
    cv2.putText(img, text, (x + int(22 * scale), y + int(24 * scale)), font, fs, (10, 10, 10), 2, cv2.LINE_AA)
    return (x, y, x2, y2)


def to_yolo(box, img_w, img_h, cls_id):
    x1, y1, x2, y2 = box
    bw = max(1, x2 - x1)
    bh = max(1, y2 - y1)
    cx = (x1 + x2) / 2 / img_w
    cy = (y1 + y2) / 2 / img_h
    return f"{cls_id} {cx:.6f} {cy:.6f} {bw / img_w:.6f} {bh / img_h:.6f}"


def generate_helmet_dataset(n_train=120, n_val=30):
    random.seed(SEED)
    np.random.seed(SEED)
    counts = {"train": n_train, "val": n_val}
    for split, n in counts.items():
        for i in range(n):
            w, h = 640, 480
            img = road_background(w, h)
            has_helmet = i % 2 == 0
            bx = random.randint(60, w - 180)
            by = random.randint(int(h * 0.35), h - 140)
            bike = draw_motorcycle(img, bx, by, scale=random.uniform(0.9, 1.4))
            head_box, helmet_flag = draw_rider(img, bike, has_helmet=has_helmet)
            # class: 0=helmet, 1=no_helmet
            cls_id = 0 if helmet_flag else 1
            name = f"pk_helmet_{split}_{i:04d}"
            img_path = HELMET_DIR / "images" / split / f"{name}.jpg"
            lbl_path = HELMET_DIR / "labels" / split / f"{name}.txt"
            cv2.imwrite(str(img_path), img)
            lbl_path.write_text(to_yolo(head_box, w, h, cls_id) + "\n", encoding="utf-8")

    data_yaml = {
        "path": str(HELMET_DIR.resolve()).replace("\\", "/"),
        "train": "images/train",
        "val": "images/val",
        "names": {0: "helmet", 1: "no_helmet"},
        "nc": 2,
    }
    (HELMET_DIR / "data.yaml").write_text(
        "\n".join(
            [
                f"path: {data_yaml['path']}",
                f"train: {data_yaml['train']}",
                f"val: {data_yaml['val']}",
                "names:",
                "  0: helmet",
                "  1: no_helmet",
                "nc: 2",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    meta = {
        "dataset": "helmet_pk",
        "locale": "Pakistan synthetic CCTV motorcycle riders",
        "classes": ["helmet", "no_helmet"],
        "train": n_train,
        "val": n_val,
        "note": "Synthetic localized dataset for FYP fine-tuning chapter",
    }
    (HELMET_DIR / "DATASET.md").write_text(
        "# Helmet PK Dataset\n\n"
        + json.dumps(meta, indent=2)
        + "\n\nClasses: `0=helmet`, `1=no_helmet`.\n",
        encoding="utf-8",
    )
    return meta


def generate_plate_dataset(n_train=120, n_val=30):
    random.seed(SEED + 1)
    np.random.seed(SEED + 1)
    counts = {"train": n_train, "val": n_val}
    for split, n in counts.items():
        for i in range(n):
            w, h = 640, 480
            img = road_background(w, h)
            # vehicle body
            vx = random.randint(80, w - 260)
            vy = random.randint(int(h * 0.4), h - 160)
            vw, vh = random.randint(160, 240), random.randint(90, 130)
            color = random.choice([(180, 180, 180), (40, 40, 40), (30, 90, 200), (200, 200, 220)])
            cv2.rectangle(img, (vx, vy), (vx + vw, vy + vh), color, -1)
            cv2.rectangle(img, (vx + 20, vy + 15), (vx + vw - 20, vy + 45), (120, 180, 220), -1)
            prefix = random.choice(PK_PREFIXES)
            digits = f"{random.randint(100, 9999)}"
            plate_text = f"{prefix}-{digits}"
            px = vx + vw // 2 - 60
            py = vy + vh - 45
            plate_box = draw_pk_plate(img, px, py, plate_text, scale=random.uniform(0.85, 1.15))
            name = f"pk_plate_{split}_{i:04d}"
            img_path = PLATE_DIR / "images" / split / f"{name}.jpg"
            lbl_path = PLATE_DIR / "labels" / split / f"{name}.txt"
            cv2.imwrite(str(img_path), img)
            # class 0 = license_plate
            lbl_path.write_text(to_yolo(plate_box, w, h, 0) + "\n", encoding="utf-8")
            # also store readable GT for OCR eval side-channel
            (PLATE_DIR / "labels" / split / f"{name}.plate.txt").write_text(plate_text, encoding="utf-8")

    (PLATE_DIR / "data.yaml").write_text(
        "\n".join(
            [
                f"path: {str(PLATE_DIR.resolve()).replace(chr(92), '/')}",
                "train: images/train",
                "val: images/val",
                "names:",
                "  0: license_plate",
                "nc: 1",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    meta = {
        "dataset": "plate_pk",
        "locale": "Pakistan provincial / ICT plate styles",
        "prefixes": PK_PREFIXES,
        "train": n_train,
        "val": n_val,
    }
    (PLATE_DIR / "DATASET.md").write_text(
        "# Plate PK Dataset\n\n" + json.dumps(meta, indent=2) + "\n",
        encoding="utf-8",
    )
    return meta


def generate_eval_clips(n_clips=8, frames=48, fps=12):
    """
    Synthetic labeled clips with per-frame / clip-level ground truth for:
    overspeed, wrong_way, no_helmet, red_light, triple_riding, none
    """
    random.seed(SEED + 2)
    scenarios = [
        {"id": "clip_overspeed_01", "label": "overspeed", "speed_gt": 82.0},
        {"id": "clip_wrongway_01", "label": "wrong_way", "direction": "up"},
        {"id": "clip_nohelmet_01", "label": "no_helmet", "has_helmet": False},
        {"id": "clip_helmet_ok_01", "label": "none", "has_helmet": True},
        {"id": "clip_redlight_01", "label": "red_light", "light": "RED"},
        {"id": "clip_triple_01", "label": "triple_riding", "riders": 3},
        {"id": "clip_nearmiss_01", "label": "near_miss", "pair": True},
        {"id": "clip_normal_01", "label": "none", "speed_gt": 45.0},
    ][:n_clips]

    gt_rows = []
    for sc in scenarios:
        w, h = 640, 480
        path = EVAL_DIR / "videos" / f"{sc['id']}.mp4"
        writer = cv2.VideoWriter(
            str(path),
            cv2.VideoWriter_fourcc(*"mp4v"),
            fps,
            (w, h),
        )
        plate = f"{random.choice(PK_PREFIXES)}-{random.randint(1000, 9999)}"
        for f in range(frames):
            img = road_background(w, h)
            # moving vehicle
            t = f / max(1, frames - 1)
            if sc["label"] == "wrong_way":
                x = int(80 + (1 - t) * (w - 220))
                y = int(h * 0.55)
            else:
                x = int(80 + t * (w - 220))
                y = int(h * 0.55 + 8 * math.sin(t * 6))

            if sc["label"] == "triple_riding":
                bike = draw_motorcycle(img, x, y, scale=1.2)
                # three stacked rider heads
                for k in range(3):
                    draw_rider(img, (bike[0], bike[1] - k * 18, bike[2], bike[3]), has_helmet=k == 0)
            elif sc["label"] in ("no_helmet", "none") and "has_helmet" in sc:
                bike = draw_motorcycle(img, x, y, scale=1.15)
                draw_rider(img, bike, has_helmet=sc["has_helmet"])
            else:
                # car-like
                cv2.rectangle(img, (x, y), (x + 150, y + 70), (200, 200, 210), -1)
                draw_pk_plate(img, x + 25, y + 35, plate, scale=0.9)

            if sc["label"] == "red_light":
                cv2.circle(img, (w - 40, 60), 16, (0, 0, 220), -1)
                cv2.line(img, (0, int(h * 0.72)), (w, int(h * 0.72)), (0, 0, 255), 2)

            if sc["label"] == "near_miss":
                cv2.rectangle(img, (x + 90, y - 10), (x + 200, y + 55), (40, 40, 40), -1)

            if sc["label"] == "overspeed":
                cv2.putText(
                    img,
                    "GT SPEED 82",
                    (20, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 255),
                    2,
                )

            writer.write(img)
        writer.release()

        ann = {
            "clip_id": sc["id"],
            "video": f"videos/{sc['id']}.mp4",
            "label": sc["label"],
            "plate_gt": plate,
            "fps": fps,
            "frames": frames,
            "metadata": {k: v for k, v in sc.items() if k not in ("id", "label")},
        }
        (EVAL_DIR / "annotations" / f"{sc['id']}.json").write_text(
            json.dumps(ann, indent=2), encoding="utf-8"
        )
        gt_rows.append(ann)

    index = {
        "dataset": "eval_clips_pk_synthetic",
        "clips": gt_rows,
        "labels": sorted({r["label"] for r in gt_rows}),
        "metrics_supported": [
            "detection_f1",
            "ocr_word_accuracy",
            "speed_mae",
            "latency_fps",
        ],
    }
    (EVAL_DIR / "ground_truth.json").write_text(json.dumps(index, indent=2), encoding="utf-8")
    (EVAL_DIR / "README.md").write_text(
        "# Evaluation Clips (Labeled)\n\n"
        "Synthetic local clips with ground-truth labels for FYP formal evaluation.\n\n"
        f"Clips: {len(gt_rows)}\nLabels: {index['labels']}\n",
        encoding="utf-8",
    )
    return index


def main():
    ensure_dirs()
    helmet = generate_helmet_dataset()
    plate = generate_plate_dataset()
    eval_idx = generate_eval_clips()
    summary = {
        "helmet_pk": helmet,
        "plate_pk": plate,
        "eval_clips": {
            "count": len(eval_idx["clips"]),
            "labels": eval_idx["labels"],
            "path": str(EVAL_DIR),
        },
    }
    (DATA / "GENERATION_REPORT.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print("Datasets generated under research/datasets/")


if __name__ == "__main__":
    main()
