# FYP-I PROJECT PROPOSAL
## Project Proposal Template

| Field | Detail |
| :--- | :--- |
| **Project Title** | AI-Powered Intelligent Traffic Monitoring and Multi-Violation Detection System |
| **Program** | [BSCS / BSAI / BSSE / BSIT] |
| **Group Members** | 1. [Name 1 & Registration Number] <br> 2. [Name 2 & Registration Number] <br> 3. [Name 3 & Registration Number] |
| **Supervisor** | [Supervisor Name] |
| **Co-Supervisor (if any)** | [Co-Supervisor Name / N/A] |
| **Semester** | 7th Semester (FYP-I) |
| **Submission Date** | October 2026 |

---

### 1. Project Title
**AI-Powered Intelligent Traffic Monitoring and Multi-Violation Detection System**

---

### 2. Introduction
Rapid urbanization and exponential increases in vehicular volume have placed unprecedented pressure on global road networks, culminating in chronic congestion, reckless driving, and elevated traffic accident rates. Conventional traffic management predominantly relies on manual monitoring by traffic wardens and static closed-circuit television (CCTV) cameras that depend on continuous human visual supervision. However, human-operated monitoring is inherently constrained by cognitive fatigue, restricted visual bandwidth, subjective judgment, and an inability to track multi-lane high-speed corridors simultaneously.

To address these critical challenges, Intelligent Transportation Systems (ITS) powered by deep learning and modern computer vision offer a transformative, automated paradigm. This project introduces the **AI-Powered Intelligent Traffic Monitoring and Multi-Violation Detection System**, a comprehensive, real-time analytical platform engineered to autonomously process urban and highway traffic surveillance video streams. By leveraging state-of-the-art object detection algorithms (YOLO11), persistent multi-object tracking (ByteTrack), trajectory mapping, and Optical Character Recognition (PaddleOCR), the system identifies vehicles, categorizes their classes, computes instantaneous vehicular speeds, enforces directional compliance (wrong-way driving), monitors motorcycle helmet safety, and extracts vehicle registration numbers. The integrated solution unifies an asynchronous FastAPI backend and a responsive React web dashboard, transforming raw, unstructured video footage into actionable, tamper-evident traffic intelligence.

---

### 3. Problem Statement
Contemporary urban traffic enforcement faces severe structural and operational deficiencies that compromise public road safety. Law enforcement authorities, municipal traffic planners, and commuters bear the burden of these shortcomings on a daily basis. Manual on-site surveillance by traffic police officers is physically perilous, resource-intensive, and inherently localized, creating vast unmonitored blind spots across urban thoroughfares and expressways. Existing automated camera systems are largely single-purpose, exorbitant to deploy, and reliant on costly hardware sensors such as inductive pavement loops or radar detectors.

Consequently, rampant traffic violations—including excessive speeding, hazardous wrong-way driving on one-way lanes or slip roads, and motorcyclists operating without protective helmets—frequently evade detection. Moreover, when infractions do occur, the lack of real-time multi-object tracking and automated license plate recognition impedes timely identification and accountable evidence archiving. These persistent enforcement gaps foster driver indiscipline, directly correlate with fatal collisions, and leave municipal authorities with fragmented traffic data incapable of supporting predictive congestion control. A scalable, automated, multi-violation detection system operating directly on standard video feeds is urgently required.

---

### 4. Proposed Solution
The proposed solution is an end-to-end, automated intelligent traffic surveillance and violation enforcement suite designed to ingest standard CCTV video footage and execute simultaneous, multi-faceted computer vision analytics without dedicated external physical sensors. The core architecture integrates an asynchronous Python FastAPI backend with a modern React and Vite analytics dashboard.

At the processing level, incoming video frames are analyzed using the cutting-edge YOLO11 neural network architecture to execute high-precision multi-class vehicle detection. These detections are immediately passed into the ByteTrack multi-object tracking algorithm, which assigns persistent tracking identifiers across frames. Utilizing geometric frame calibrations and directional trajectory vectors, the system computes frame-by-frame speed estimation to identify overspeeding and evaluates motion angles to flag wrong-way violations. In parallel, a specialized vision sub-pipeline inspects detected motorcyclists to ascertain helmet compliance, while a dedicated plate localization model coupled with PaddleOCR reads vehicle license plate characters. All verified violations—accompanied by annotated visual evidence clips, timestamped records, and numerical telemetry—are persistently stored in a relational SQLite database via SQLAlchemy and compiled into portable JSON audit reports. The intuitive web dashboard allows law enforcement personnel to upload footage, monitor interactive traffic analytics, inspect violation evidence, and export official enforcement logs.

---

### 5. Objectives
1. **To Develop and Deploy** a high-accuracy deep learning detection and tracking pipeline utilizing YOLO11 and ByteTrack for multi-class vehicle identification (cars, motorcycles, buses, trucks) and persistent trajectory tracing across dense traffic surveillance feeds.
2. **To Implement** automated, real-time violation detection algorithms that analyze spatial-temporal vehicle kinematics to accurately flag overspeeding vehicles and illegal wrong-way directional maneuvers.
3. **To Design and Integrate** a specialized rider safety and vehicle identification pipeline that assesses motorcycle helmet compliance and executes Automated License Plate Recognition (ALPR) via PaddleOCR.
4. **To Automate** violation recording, evidence generation, and audit logging by programmatically rendering annotated video streams and persisting structured violation telemetry in a relational SQLite database and downloadable JSON schemas.
5. **To Evaluate and Validate** the complete system through an interactive, full-stack web dashboard built with FastAPI and React, assessing detection accuracy, frame processing latency, and operational usability under realistic traffic conditions.

---

### 6. Key Features / Functionalities
1. **Real-Time Multi-Class Vehicle Detection & Classification:** Robust localization and categorization of traffic participants, including passenger cars, commercial buses, freight trucks, and two-wheelers.
2. **Persistent Multi-Object Tracking (MOT):** Assignment and temporal maintenance of unique vehicle tracking IDs (ByteTrack) to prevent duplicate counts and maintain continuous movement histories.
3. **Bi-Directional Traffic Counting & Flow Analysis:** Configurable virtual counting lines that register vehicle boundary crossings, providing accurate directional volume metrics.
4. **Calibrated Speed Estimation & Overspeed Alerting:** Mathematical pixel-to-meter displacement mapping across temporal video frames to calculate vehicle speeds and flag speed-limit infractions.
5. **Wrong-Way & Illegal Lane Direction Detection:** Trajectory vector angle analysis to identify vehicles traversing against the designated lane traffic flow.
6. **Motorcycle Helmet Compliance Monitoring:** Computer vision classification inspecting two-wheeler riders to detect the presence or absence of protective headgear.
7. **Automated License Plate Recognition (ALPR / OCR):** Automatic localization of license plates and high-accuracy optical character recognition (PaddleOCR) for vehicle identification.
8. **Annotated Video Evidence Generation:** Automated compilation of processed video streams featuring bounding boxes, tracking trajectories, speed overlays, and highlighted violation banners.
9. **Centralized Relational Storage & JSON Audit Reports:** Structured persistence of vehicle metrics and violation logs in SQLite via SQLAlchemy ORM, alongside portable JSON reporting files.
10. **Interactive Web Management Dashboard:** A modern React + Vite interface facilitating seamless video uploads, statistical visualizations, violation review tables, video playback, and database export tools.

---

### 7. Target Users
1. **Traffic Police & Law Enforcement Agencies:** Field supervisors and command room officers requiring automated violation logging, evidence compilation, and swift citation generation.
2. **Urban Municipalities & City Traffic Management Centers:** City administrators seeking precise vehicle count distributions, congestion metrics, and road-usage patterns to optimize signal timings and road planning.
3. **Highway, Motorway & Toll Plaza Authorities:** Operators managing high-speed corridors that require continuous speed monitoring, lane discipline enforcement, and automated entry/exit counting.
4. **Smart City Surveillance Command Centers:** Centralized municipal safety personnel integrating multiple video feeds for consolidated urban monitoring.
5. **Road Safety Auditors & Transportation Researchers:** Analysts evaluating traffic behavioral trends, violation hotspots, and accident causality factors to formulate informed road-safety policies.

---

### 8. Technology / Tools

| Component | Proposed Technology / Tool | Purpose & Justification |
| :--- | :--- | :--- |
| **Frontend** | React 18, Vite, JavaScript (ES6+), Axios, Bootstrap 5 | Responsive, component-driven user interface for video uploading, real-time analytical charts, violation tables, and video playback. |
| **Backend** | Python 3.11, FastAPI, Uvicorn (ASGI) | High-concurrency, asynchronous REST API architecture delivering rapid endpoints, video streaming, and modular service pipelines. |
| **Database** | SQLite, SQLAlchemy ORM | Lightweight, zero-configuration relational database management providing structured persistence for vehicle profiles and violation records. |
| **Framework / Platform** | Node.js, PyTorch, Ultralytics Framework | Deep learning development runtime and cross-platform runtime environments for machine learning inference and frontend bundling. |
| **APIs / AI Tools** | Ultralytics YOLO11, ByteTrack, OpenCV (cv2), PaddleOCR | State-of-the-art deep learning vision suite for vehicle/helmet/plate detection, spatial tracking, video frame manipulation, and optical character recognition. |
| **Other Tools** | Git, GitHub, Postman, VS Code, Python Virtual Environment (`venv`) | Version control, API endpoint testing, integrated development environment, and isolated dependency management. |

---

### 9. Innovation / Novelty
Unlike conventional traffic monitoring systems that depend on fragmented, single-task cameras or capital-intensive physical sensors (e.g., radar guns, inductive road loops), this project delivers a **unified, multi-violation computer vision pipeline** operating directly on commodity CCTV video streams. The innovation lies in the synchronized integration of deep learning architectures: combining YOLO11's rapid object localization with ByteTrack's temporal tracking, geometric trajectory kinematics, helmet safety classification, and PaddleOCR text extraction within a single computational workflow. Furthermore, the system eliminates traditional software bottlenecks by decoupling heavy video inference through a modular FastAPI service and presenting a lightweight, web-native React dashboard. This provides automated, tamper-resistant digital evidence, statistical breakdowns, and license plate extraction at a fraction of the cost of proprietary commercial traffic hardware.

---

### 10. Expected Outcome
Upon successful completion of the project, a fully functional, end-to-end intelligent traffic monitoring and violation enforcement software application will be delivered. The tangible outcomes comprise:
1. A calibrated, multi-stage computer vision engine capable of processing traffic surveillance videos to detect vehicles, estimate speeds, identify wrong-way trajectories, verify helmet compliance, and read license plate numbers.
2. An automated video annotation subsystem that outputs high-definition processed MP4 videos embedded with visual tracking overlays, speed tags, and violation alerts.
3. A robust relational database schema containing structured violation logs, timestamps, vehicle categories, and associated license plate strings, accompanied by standardized JSON reporting exports.
4. A production-ready React web application featuring an administrative dashboard for video uploads, dynamic statistical charts, interactive violation audit tables, video playback, and database backup downloads.

---

### 11. References
```text
[1] J. Terven, D. Cordova-Esparza, and J. A. Romero-González, "A Comprehensive Review of YOLO: From YOLOv1 to YOLOv8 and Beyond," ACM Computing Surveys, vol. 56, no. 6, pp. 1–35, 2023.
[2] Y. Zhang, P. Sun, Y. Jiang, D. Yu, F. Weng, Z. Yuan, P. Luo, W. Liu, and X. Wang, "ByteTrack: Multi-Object Tracking by Associating Every Detection Box," in Proc. European Conf. Computer Vision (ECCV), 2022, pp. 1–21.
[3] Y. Du et al., "PP-OCR: A Practical Ultra Lightweight OCR System," arXiv preprint arXiv:2009.09941, 2020.
[4] Ultralytics, "YOLO11: State-of-the-Art Real-Time Object Detection and Segmentation," Ultralytics Documentation, 2024. [Online]. Available: https://docs.ultralytics.com/models/yolo11/
[5] G. Bradski, "The OpenCV Library," Dr. Dobb's Journal of Software Tools, vol. 25, no. 11, pp. 120–125, 2000.
[6] S. Tiwary and A. K. Pal, "Vision-Based Intelligent Traffic Surveillance and Violation Detection: A Survey," IEEE Transactions on Intelligent Transportation Systems, vol. 24, no. 4, pp. 3672–3691, 2023.
[7] S. Ramirez, M. A. Sotelo, and I. Parra, "Automated Number Plate Recognition and Multi-Vehicle Tracking for Highway Surveillance," IEEE Access, vol. 10, pp. 88214–88229, 2022.
[8] S. Tiari, F. Karim, and M. Rahman, "Real-Time Helmet Violation and Speed Estimation in Mixed Urban Traffic Using Deep Learning," IEEE Transactions on Intelligent Vehicles, vol. 8, no. 2, pp. 1420–1431, 2023.
```

---

### Supplementary Section: System Architecture & FYP-I Milestones

#### A. Architectural Workflow
```text
+---------------------------------------------------------------------------------+
|                                USER INTERACTION                                 |
|               React 18 + Vite Web Dashboard (Upload, Monitoring, Audit)         |
+---------------------------------------------------------------------------------+
                                       │ (REST API / JSON / Video Stream)
                                       ▼
+---------------------------------------------------------------------------------+
|                                FASTAPI BACKEND                                  |
|         Upload Controller ─── Pipeline Orchestrator ─── Database Manager        |
+---------------------------------------------------------------------------------+
                                       │
                                       ▼
+---------------------------------------------------------------------------------+
|                            COMPUTER VISION PIPELINE                             |
|  ┌─────────────────────┐    ┌─────────────────────┐    ┌─────────────────────┐  |
|  │  YOLO11 Detection   │───▶│  ByteTrack Tracker  │───▶│ Trajectory Analysis │  |
|  └─────────────────────┘    └─────────────────────┘    └─────────────────────┘  |
|             │                          │                          │             |
|             ▼                          ▼                          ▼             |
|  ┌─────────────────────┐    ┌─────────────────────┐    ┌─────────────────────┐  |
|  │  Counting Lines     │    │  Speed Estimation   │    │ Wrong-Way Detection │  |
|  └─────────────────────┘    └─────────────────────┘    └─────────────────────┘  |
|             │                          │                          │             |
|             ▼                          ▼                          ▼             |
|  ┌─────────────────────┐    ┌─────────────────────┐    ┌─────────────────────┐  |
|  │   Helmet Detector   │    │ Plate Detector/ALPR │    │ PaddleOCR Extraction│  |
|  └─────────────────────┘    └─────────────────────┘    └─────────────────────┘  |
+---------------------------------------------------------------------------------+
                                       │
                                       ▼
+---------------------------------------------------------------------------------+
|                         STORAGE, LOGGING & PERSISTENCE                          |
|    Annotated MP4 Output    │    SQLite (SQLAlchemy)    │    violations.json     |
+---------------------------------------------------------------------------------+
```

#### B. FYP-I vs. FYP-II Scope Distribution
* **FYP-I (Current Semester - 7th Semester):**
  * Problem domain formalization, requirement gathering, and literature review.
  * System architecture and modular service pipeline design.
  * Core vehicle detection model integration (YOLO11) and multi-object tracking (ByteTrack).
  * Implementation of vehicle counting lines and baseline speed estimation.
  * Initial wrong-way and helmet detection logic.
  * Backend API scaffolding using FastAPI and initial SQLite schema.
  * Frontend dashboard prototype for video upload and result display.
* **FYP-II (Subsequent Semester - 8th Semester):**
  * Fine-tuning specialized helmet and license plate recognition models on localized traffic datasets (e.g., regional license plate variations and dense motorcycle occlusion).
  * Perspective transformation and homography calibration for camera-angle-invariant speed precision.
  * Real-time RTSP IP-camera live video streaming support.
  * Automated e-ticketing and citation report PDF generation.
  * Comprehensive performance benchmarking, edge optimization (TensorRT / ONNX), and final deployment.
