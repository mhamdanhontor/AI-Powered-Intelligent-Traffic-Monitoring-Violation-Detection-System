# Research Chapter — Datasets, Fine-Tuning & Evaluation

This folder is the **FYP research track** that backs the product UI/API:

| Asset | Purpose |
|---|---|
| `datasets/generate_pk_datasets.py` | Builds Pakistani helmet/plate datasets + labeled eval clips |
| `datasets/helmet_pk/` | YOLO dataset (`helmet` / `no_helmet`) |
| `datasets/plate_pk/` | YOLO dataset (PK plate localization) |
| `datasets/eval_clips/` | Labeled local clips + `ground_truth.json` |
| `train_finetune_pk.py` | Fine-tunes and deploys `helmet_pk.pt` / `license_plate_pk.pt` |
| `evaluate_labeled_clips.py` | Formal metrics on labeled clips |
| `notebooks/` | Thesis-ready walkthrough notebooks |

## Quick start

```powershell
.\venv\Scripts\Activate.ps1
python research/datasets/generate_pk_datasets.py
python research/train_finetune_pk.py --epochs 8 --imgsz 416 --batch 8
python research/evaluate_labeled_clips.py
```

Fine-tuned weights are copied to:

- `backend/weights/helmet_pk.pt`
- `backend/weights/license_plate_pk.pt`

The backend auto-prefers `*_pk.pt` when present.
