# AI Traffic Analysis System

An AI-powered traffic monitoring and analysis system for processing CCTV/traffic videos with computer vision. The project combines a **FastAPI backend**, **React + Vite dashboard**, **YOLO11**, **OpenCV**, **PaddleOCR**, **SQLAlchemy/SQLite**, and **JSON reporting**.

**Version 3.0 (FYP standout build)** adds JWT/RBAC security, homography speed calibration, red-light / triple-riding / near-miss detection, evidence hashing, PDF e-challans, multi-camera command center, congestion forecasting, formal evaluation suite, and ONNX edge hooks.

## Features

- Vehicle detection with YOLO11
- Vehicle tracking and track IDs (ByteTrack)
- Bidirectional vehicle counting (Adaptive lines)
- Vehicle classification
- Counting-line analysis
- Speed-estimation pipeline (Bidirectional + Homography calibration + Trajectory fallback)
- Wrong-way detection (Adaptive dominant flow)
- Helmet-status detection pipeline (Fixed false positive filtering)
- Number-plate detection and cached OCR pipeline with **Pakistan plate validation**
- **Red-light / stop-line violation detection**
- **Motorcycle triple-riding detection**
- **Near-miss / collision-risk analytics**
- **Overweight vehicle violation detection** (3D volumetric load & perspective estimation)
- **Road surface pothole & crater hazard detection**
- **Vehicle littering & trash-dropping detection**
- **Automated Electronic Challan (E-Citation) + PDF/HTML receipts + public verify URL**
- **Tamper-evident evidence packages** (watermarked frames + SHA-256)
- **Live stream hardening** (RTSP / IP webcam / laptop cam + reconnect)
- **Multi-camera command center**
- **Predictive congestion forecasting**
- **Formal evaluation suite** (precision/recall/F1, OCR accuracy, speed MAE, FPS)
- **ONNX export / edge benchmark hooks**
- **JWT authentication, RBAC roles (admin/officer/viewer/auditor), audit trail**
- Official printable/downloadable E-Challan receipts with fine amounts and legal violation codes
- Traffic-violation recording with multi-video isolation
- Annotated processed-video generation (HUD stats, defect & violation tags)
- SQLite persistence (Violations, Tracked Vehicles, Challans, Users, Evidence, Cameras, Metrics)
- JSON reporting
- React + Vite secure dashboard (login gate + enhanced modules)
- Processed-video playback and download
- JSON report download
- SQLite database download

## Architecture

```text
React + Vite Dashboard
        |
        | REST API
        v
FastAPI Backend
        |
        v
Computer Vision Pipeline
  |       |       |       |
YOLO   Tracking  OCR   Analytics
  |       |       |       |
  +-------+-------+-------+
          |
          v
   Processed Video
          |
     +----+----+
     |         |
   SQLite     JSON
```

## Technology Stack

### Backend
- Python 3.11
- FastAPI
- Uvicorn
- OpenCV
- Ultralytics YOLO / YOLO11
- PaddleOCR
- SQLAlchemy
- SQLite

### Frontend
- React
- Vite
- JavaScript
- Axios
- Bootstrap

## Project Structure

```text
AI-Traffic-Analysis-System/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── routes.py
│   │   │   └── dashboard.py
│   │   ├── models/
│   │   │   └── violation_model.py
│   │   ├── services/
│   │   │   ├── detection_service.py
│   │   │   ├── vehicle_pipeline.py
│   │   │   ├── vehicle.py
│   │   │   ├── upload_service.py
│   │   │   └── ocr_service.py
│   │   ├── database.py
│   │   ├── config.py
│   │   ├── init_db.py
│   │   └── main.py
│   ├── weights/
│   │   └── yolo11n.pt
│   ├── uploads/
│   ├── output/
│   ├── traffic_analysis.db
│   ├── violations.json
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   │   └── api.js
│   │   ├── components/
│   │   ├── hooks/
│   │   │   └── useUpload.js
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── public/
│   ├── package.json
│   └── vite.config.js
│
├── archive/
├── .gitignore
├── LICENSE
└── README.md
```

> The exact file list may change as the project develops.

## Requirements

Install:

- Python 3.11
- Node.js
- npm
- Git

## Installation

Clone the repository:

```bash
git clone https://github.com/mhamdanhontor/AI-Powered-Intelligent-Traffic-Monitoring-Violation-Detection-System
cd AI-Traffic-Analysis-System
```

### Backend

Create the virtual environment:

```powershell
py -3.11 -m venv venv
```

Activate it:

```powershell
.env\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.env\Scripts\Activate.ps1
```

Install dependencies:

```powershell
cd backend
pip install -r requirements.txt
```

Initialize SQLite:

```powershell
python -m app.init_db
```

### Frontend

Open another terminal:

```powershell
cd frontend
npm install
```

## YOLO Model

The project expects the YOLO model in:

```text
backend/weights/yolo11n.pt
```

The model can be loaded with:

```python
from ultralytics import YOLO

model = YOLO("yolo11n.pt")
```

Make sure the configured model path matches the actual project structure.

## Running the System

### Terminal 1 — Backend

```powershell
.env\Scripts\Activate.ps1
cd backend
uvicorn app.main:app --reload
```

Backend:

```text
http://127.0.0.1:8000
```

FastAPI documentation:

```text
http://127.0.0.1:8000/docs
```

### Terminal 2 — Frontend

```powershell
cd frontend
npm run dev
```

Frontend:

```text
http://localhost:5173
```

### Demo logins (RBAC)

| Username | Password | Role |
|---|---|---|
| `admin` | `Admin@Traffic2026` | Full access + ONNX export |
| `officer` | `Officer@Traffic2026` | Enforcement / calibration |
| `viewer` | `Viewer@Traffic2026` | Read-mostly dashboard |
| `auditor` | `Auditor@Traffic2026` | Audit + metrics |

Login is required for the dashboard. Advanced modules live under `/api/auth`, `/api/calibration`, `/api/evaluation`, `/api/cameras`, `/api/evidence`, `/api/congestion`, `/api/edge`.

## Processing Workflow

```text
Select CCTV Video
       |
       v
React Upload
       |
       v
POST /api/upload
       |
       v
Save Uploaded Video
       |
       v
YOLO Detection
       |
       v
Vehicle Tracking
       |
       +--> Counting
       +--> Speed Estimation
       +--> Direction / Wrong-Way Detection
       +--> Helmet Status
       +--> Number Plate / OCR
       |
       v
Violation Recording
       |
       +--> SQLite
       +--> JSON
       |
       v
Annotated MP4
       |
       v
React Dashboard
```

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Backend health |
| POST | `/api/upload` | Upload and process video |
| GET | `/api/violations` | Get stored violations |
| GET | `/api/statistics` | Get violation statistics |
| GET | `/api/vehicles` | Get vehicle dashboard data |
| GET | `/api/challans` | Get electronic citations / challans |
| GET | `/api/challans/{challan_no}` | Get specific challan details |
| GET | `/api/potholes` | Get road surface defects & potholes |
| GET | `/api/output/{filename}` | Stream processed video |
| GET | `/api/database/download` | Download SQLite database |

## Example Processing Response

```json
{
  "message": "Video Processed Successfully",
  "uploaded_video": {
    "filename": "example.avi",
    "original_name": "traffic.avi"
  },
  "statistics": {
    "total_unique_vehicles": 27,
    "vehicle_breakdown": {
      "car": 26,
      "bus": 1
    }
  },
  "vehicles_crossed": 0,
  "speed_estimation": {},
  "violations": [],
  "output_video": "backend/output/example.mp4"
}
```

## Traffic Violations

The current violation structure supports categories such as:

```text
overspeed
wrong_way
no_helmet
```

A violation may contain:

- Violation type
- Track ID
- Vehicle type
- Confidence
- Frame number
- Timestamp
- Additional metadata

Example:

```json
{
  "violation_type": "wrong_way",
  "track_id": 253,
  "vehicle_type": "car",
  "frame_number": 16,
  "confidence": 0.68,
  "timestamp": "16:30:57",
  "metadata": {
    "direction": "up",
    "allowed_direction": "down"
  }
}
```

## Dashboard

The React dashboard provides:

- Video upload
- Processing feedback
- Vehicle statistics
- Overspeed count
- Wrong-way count
- No-helmet count
- Traffic violation table
- Vehicle information
- Processed-video playback
- Processed-video download
- JSON report download
- SQLite database download

Processed video is accessed through:

```text
/api/output/<filename>.mp4
```

The browser should not receive or use the backend's Windows filesystem path directly.

## Storage

### Uploaded videos

```text
backend/uploads/
```

### Processed videos

```text
backend/output/
```

### SQLite

```text
backend/traffic_analysis.db
```

### JSON

The project stores traffic-analysis information in JSON format for portable reporting.

## Database

SQLAlchemy is used with SQLite.

Current database URL:

```python
DATABASE_URL = "sqlite:///traffic_analysis.db"
```

Initialize the database with:

```powershell
python -m app.init_db
```

The dashboard can download the SQLite database through:

```text
GET /api/database/download
```

## JSON Reporting

The JSON report can contain:

- Uploaded-video information
- Vehicle statistics
- Vehicle breakdown
- Vehicles crossed
- Speed-estimation information
- Traffic violations
- Processed-video information

JSON is useful for inspection, sharing, debugging, and downstream processing.

## Troubleshooting

### `ModuleNotFoundError: No module named 'app'`

Run Uvicorn from `backend`:

```powershell
cd backend
uvicorn app.main:app --reload
```

Do not run it from `backend/app`.

### PowerShell virtual-environment error

Use:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.env\Scripts\Activate.ps1
```

### Frontend API 404

The frontend uses the `/api` Vite proxy. API URLs should use:

```text
/api/upload
/api/vehicles
/api/violations
/api/statistics
/api/output/file.mp4
/api/database/download
```

### Processed video 404

The correct browser URL is:

```text
/api/output/{filename}.mp4
```

not:

```text
/output/{filename}.mp4
```

### Database download 404

Use:

```text
/api/database/download
```

and verify that:

```text
backend/traffic_analysis.db
```

exists.

### PaddleOCR model messages

Messages such as:

```text
Model files already exist. Using cached files.
```

normally mean the required model is already cached locally.

### MSMPEG4 warnings

Some older CCTV videos can produce FFmpeg/OpenCV messages such as:

```text
[msmpeg4v1] ext header missing
```

These can occur with older or imperfectly encoded source footage. If processing completes and the output MP4 is created, the warning does not necessarily mean that the complete pipeline failed.

## GitHub

Initialize Git:

```powershell
git init
```

Add the remote:

```powershell
git remote add origin https://github.com/mhamdanhontor/AI-Powered-Intelligent-Traffic-Monitoring-Violation-Detection-System
```

Check:

```powershell
git status
```

Commit:

```powershell
git add .
git commit -m "Initial project release"
```

Push:

```powershell
git branch -M main
git push -u origin main
```

## `.gitignore`

Recommended entries:

```gitignore
venv/
__pycache__/
*.pyc
node_modules/
.env
uploads/
output/
*.db
*.sqlite
*.sqlite3
```

Large model files such as `yolo11n.pt` may require Git LFS or another model-distribution approach if they exceed the repository host's file limits.

## Development Notes

The backend is organized into:

```text
api/
models/
services/
database.py
config.py
main.py
```

The frontend is organized into:

```text
api/
components/
hooks/
App.jsx
main.jsx
```

This separation allows the computer-vision pipeline, REST API, storage, and dashboard to be developed independently.

## Future Development

The architecture supports continued development in areas including:

- More accurate camera calibration
- Improved speed calibration
- Improved wrong-way detection
- Improved helmet detection
- Improved number-plate recognition
- Additional vehicle classes
- Historical analytics
- Search and filtering
- Dashboard charts
- Multi-camera support
- Real-time camera streams
- Authentication
- Deployment
- Standalone application packaging

## Project Status

The project currently integrates:

```text
Computer Vision
      +
Vehicle Tracking
      +
Traffic Analytics
      +
FastAPI
      +
SQLite
      +
JSON Reporting
      +
React Dashboard
      +
Processed Video
```

It is intended as a university, research, learning, and portfolio project demonstrating an end-to-end AI/computer-vision application.

## Disclaimer

This project is intended for educational, research, and portfolio purposes.

Traffic-analysis results depend on input-video quality, camera position, lighting, model performance, calibration parameters, and detection thresholds.

The system should not be treated as a certified traffic-enforcement system without appropriate validation, calibration, testing, and applicable legal/regulatory approval.

## License

This project is released under the MIT License. See [LICENSE](LICENSE).

## Author

**Muhammad Hamdan**

AI / Computer Vision Project

GitHub:

```text
https://github.com/mhamdanhontor/AI-Powered-Intelligent-Traffic-Monitoring-Violation-Detection-SystemE
```
