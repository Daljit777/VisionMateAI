# VisionMate AI — Complete Technology Stack Report

## 1. Project Overview

| Field | Details |
|---|---|
| **Project Name** | VisionMate AI |
| **Version** | 1.0.0 |
| **Platform** | Windows Desktop (64-bit) |
| **Language** | Python 3.9+ |
| **Purpose** | AI-powered accessibility assistant for visually impaired and blind users |
| **Core Function** | Real-time object detection, voice guidance, and obstacle warnings using live webcam feed |
| **Architecture** | Modular, multi-threaded, offline-capable desktop application |

---

## 2. Technology Stack Summary

### 2.1 Frontend / Desktop UI

| Technology | Version | Role |
|---|---|---|
| **PySide6** (Qt for Python) | 6.5+ | Cross-platform desktop GUI framework — windows, widgets, layouts, event loop |
| **Custom QSS Stylesheet** | — | Dark cyberpunk theme with glassmorphism effects, neon accents, and glowing animations |
| **Custom QPainter Widgets** | — | AI Orb animation, voice waveform indicator, stat cards, glow separators — all rendered via QPainter |
| **QThread** | (PySide6) | Background camera capture thread — keeps UI responsive while AI runs inference |
| **QStackedWidget** | (PySide6) | Multi-page navigation (Detection → History → Settings) |
| **QTimer** | (PySide6) | Periodic UI updates — FPS counter, uptime clock, voice waveform animation |

### 2.2 AI & Computer Vision

| Technology | Version | Role |
|---|---|---|
| **YOLOv8m** (Ultralytics) | 8.0+ | Real-time object detection — 80 COCO classes, medium model for high accuracy |
| **OpenCV** (cv2) | 4.8+ | Camera capture, frame processing, image manipulation, bounding box rendering |
| **PyTorch** | 2.0+ | Deep learning backend powering YOLOv8 inference (CPU and GPU) |
| **TorchVision** | 0.15+ | Image transforms and utilities used by the YOLO pipeline |
| **NumPy** | 1.24+ | Array operations for frame processing and distance calculations |

### 2.3 Speech & Voice

| Technology | Version | Role |
|---|---|---|
| **pyttsx3** | 2.90+ | Offline text-to-speech engine — uses Windows SAPI5 backend |
| **Windows SAPI5** | (System) | Microsoft Speech API — built-in speech synthesis voices (Zira, David, etc.) |

### 2.4 Database

| Technology | Version | Role |
|---|---|---|
| **SQLite3** | (Python stdlib) | Lightweight embedded database for detection history, settings, and logs |
| **WAL Mode** | — | Write-Ahead Logging for concurrent read/write performance |

### 2.5 Packaging & Distribution

| Technology | Version | Role |
|---|---|---|
| **PyInstaller** | 6.0+ | Packages the entire application into a standalone `.exe` for Windows |
| **Virtual Environment** (venv) | (Python stdlib) | Isolated dependency management |

---

## 3. Architecture Diagram

```mermaid
graph TD
    A["main.py<br/>Application Entry Point"] --> B["QApplication<br/>Qt Event Loop"]
    B --> C["MainWindow<br/>Central Controller"]

    C --> D["Sidebar Navigation"]
    C --> E["Page: Detection"]
    C --> F["Page: History"]
    C --> G["Page: Settings"]

    E --> H["CameraWorker<br/>(QThread)"]
    H --> I["OpenCV<br/>VideoCapture"]
    H --> J["ObjectDetector<br/>YOLOv8m"]

    J --> K["Distance Estimation<br/>Pinhole Camera Model"]
    J --> L["Position Classification<br/>Left / Center / Right"]
    J --> M["Obstacle Detection"]
    J --> N["Scene Description<br/>Generator"]

    C --> O["VoiceAssistant"]
    O --> P["TTSEngine<br/>pyttsx3 (daemon thread)"]
    P --> Q["Windows SAPI5"]

    C --> R["DatabaseManager<br/>SQLite Singleton"]
    R --> S["detection_history"]
    R --> T["app_settings"]
    R --> U["voice_commands"]

    style A fill:#00D4FF20,stroke:#00D4FF
    style J fill:#7B2FFF20,stroke:#7B2FFF
    style P fill:#00FF8820,stroke:#00FF88
    style R fill:#FF6B3520,stroke:#FF6B35
```

---

## 4. Module Breakdown

### 4.1 Core Modules

| Module | File | Description |
|---|---|---|
| **Entry Point** | `main.py` | Bootstraps Qt app, configures logging, launches MainWindow |
| **Configuration** | `config/settings.py` | All 50+ constants — camera, YOLO, voice, database, UI theme |
| **Main Window** | `ui/main_window.py` | Central controller — wires camera, detector, voice, and all pages |

### 4.2 AI / Detection Engine

| Module | File | Description |
|---|---|---|
| **Object Detector** | `ai/detector.py` | YOLOv8 inference, bounding box rendering, distance estimation, scene description |
| **Camera Worker** | `ai/camera_worker.py` | Background QThread — captures frames, runs detection pipeline, emits Qt signals |

**Key AI Features:**
- **Object Detection**: YOLOv8m detects 80 COCO object classes (person, car, bottle, chair, phone, etc.)
- **Distance Estimation**: Uses pinhole camera model — `distance = (real_width × focal_length) / pixel_width`
- **Position Classification**: Divides frame into thirds → "on your left", "ahead", "on your right"
- **Obstacle Classification**: Flags dangerous objects (furniture, vehicles, stairs) for urgent warnings
- **Scene Description**: Generates natural language — *"There is a person ahead; a chair to the left"*
- **Consistency Filter**: Tracks consecutive frame counts per label — only announces objects seen 2+ frames in a row

### 4.3 Voice System

| Module | File | Description |
|---|---|---|
| **Voice Assistant** | `voice/voice_assistant.py` | TTS engine + announcement logic with per-label cooldown |

**Key Voice Features:**
- **Non-blocking architecture**: TTS runs in a dedicated daemon thread with a capped queue (max 2 items)
- **Fresh engine per utterance**: Creates a new pyttsx3 instance for every speech to avoid Windows SAPI5 hang bug
- **Per-label cooldown**: Won't repeat the same object name within 3 seconds
- **Confidence gating**: Only announces detections above 50% confidence
- **Priority system**: Obstacle warnings clear the queue and speak immediately

### 4.4 UI System

| Module | File | Description |
|---|---|---|
| **Stylesheet** | `ui/styles.py` | 300+ line QSS theme — dark glassmorphism with neon accents |
| **Custom Widgets** | `ui/widgets.py` | AIOrb, StatCard, CameraLabel, DetectionFeed, VoiceWave, GlowSeparator |
| **Detection Page** | `ui/page_detection.py` | Live camera feed, mode buttons, AI orb, stats, detection log |
| **History Page** | `ui/page_history.py` | Filterable QTableWidget with stats cards, mode filter, auto-refresh |
| **Settings Page** | `ui/page_settings.py` | Sliders, spinboxes, checkboxes for camera/AI/voice config — persisted to SQLite |

### 4.5 Database Layer

| Module | File | Description |
|---|---|---|
| **DB Manager** | `database/db_manager.py` | Thread-safe SQLite singleton with WAL mode |

**Database Tables:**

| Table | Columns | Purpose |
|---|---|---|
| `detection_history` | id, timestamp, mode, objects (JSON), scene_desc, confidence, distance | Stores every detection event |
| `ocr_history` | id, timestamp, raw_text, language | OCR scan results |
| `voice_commands` | id, timestamp, command, result | Voice command log |
| `app_settings` | key, value (JSON), updated_at | Persistent settings store |

### 4.6 Utilities

| Module | File | Description |
|---|---|---|
| **Helpers** | `utils/helpers.py` | Camera probing, frame resizing, text overlay, distance formatting |

---

## 5. Project Structure

```
VisionMateAI/
├── main.py                      # Application entry point
├── requirements.txt             # Python dependencies
├── build.py                     # PyInstaller packaging script
├── README.md                    # Documentation
│
├── config/
│   ├── __init__.py
│   └── settings.py              # All configuration constants
│
├── ui/
│   ├── __init__.py
│   ├── main_window.py           # QMainWindow + controller
│   ├── page_detection.py        # Live detection dashboard
│   ├── page_history.py          # Detection history browser
│   ├── page_settings.py         # Settings page
│   ├── widgets.py               # Custom animated widgets
│   └── styles.py                # Cyberpunk dark theme
│
├── ai/
│   ├── __init__.py
│   ├── detector.py              # YOLOv8 inference engine
│   └── camera_worker.py         # Background camera thread
│
├── voice/
│   ├── __init__.py
│   └── voice_assistant.py       # TTS engine + announcements
│
├── ocr/
│   ├── __init__.py
│   └── ocr_engine.py            # Tesseract OCR pipeline (optional)
│
├── database/
│   ├── __init__.py
│   └── db_manager.py            # SQLite persistence layer
│
├── utils/
│   ├── __init__.py
│   └── helpers.py               # Shared utilities
│
├── assets/
│   └── snapshots/               # Saved camera snapshots
│
├── models/                      # YOLO model weights (auto-downloaded)
│   └── yolov8m.pt               # ~50 MB
│
├── database/
│   └── visionmate.db            # SQLite database file
│
└── logs/
    └── visionmate.log           # Application log file
```

---

## 6. Key Algorithms & Techniques

### 6.1 Object Detection — YOLOv8

| Aspect | Details |
|---|---|
| **Model** | YOLOv8m (medium) — 25.9M parameters |
| **Training Data** | COCO dataset — 80 object classes |
| **Inference** | Single-shot detection, real-time on CPU |
| **Confidence Threshold** | 0.65 (high, to eliminate false positives) |
| **IOU Threshold** | 0.45 (Non-Maximum Suppression) |
| **Max Detections** | 20 per frame |

### 6.2 Distance Estimation — Pinhole Camera Model

```
distance = (known_real_width × focal_length) / bounding_box_pixel_width
```

| Object | Known Real Width |
|---|---|
| Person | 0.5 m |
| Car | 1.8 m |
| Bottle | 0.075 m |
| Chair | 0.5 m |
| Laptop | 0.35 m |
| Default | 0.3 m |

### 6.3 Consistency Filter (False Positive Elimination)

```
For each frame:
    current_labels = {detected objects in this frame}
    for each label in current_labels:
        streak[label] += 1
    remove labels NOT in current frame (streak resets to 0)
    only announce if streak[label] >= 2
```

This eliminates flickering false positives (e.g., "cat" appearing for 1 frame then disappearing).

### 6.4 Voice Queue Management

```
MAX_QUEUE_SIZE = 2

When adding new speech:
    while queue.size >= MAX_QUEUE_SIZE:
        drop oldest item
    add new item

Result: Voice always describes what's happening RIGHT NOW
```

---

## 7. Threading Architecture

```mermaid
graph LR
    A["Main Thread<br/>(Qt Event Loop)"] -->|"Signals"| B["Camera Thread<br/>(QThread)"]
    A -->|"Queue"| C["TTS Thread<br/>(daemon)"]
    B -->|"frame_ready<br/>result_ready"| A
    A -->|"speak()"| C
    C -->|"pyttsx3<br/>runAndWait()"| D["Windows SAPI5"]

    style A fill:#00D4FF20,stroke:#00D4FF
    style B fill:#7B2FFF20,stroke:#7B2FFF
    style C fill:#00FF8820,stroke:#00FF88
```

| Thread | Type | Purpose |
|---|---|---|
| **Main Thread** | Qt Event Loop | UI rendering, signal handling, user interaction |
| **Camera Thread** | QThread | Frame capture + YOLO inference (non-blocking) |
| **TTS Thread** | Python daemon thread | Speech synthesis (non-blocking, capped queue) |

---

## 8. Dependencies List

```
PySide6>=6.5.0                # Qt GUI framework
opencv-python>=4.8.0          # Computer vision
ultralytics>=8.0.0            # YOLOv8 object detection
torch>=2.0.0                  # PyTorch deep learning backend
torchvision>=0.15.0           # Image utilities
pyttsx3>=2.90                 # Offline text-to-speech
numpy>=1.24.0                 # Numerical computing
Pillow>=10.0.0                # Image processing
scipy>=1.4.1                  # Scientific computing (YOLO dependency)
matplotlib>=3.3.0             # Plotting (YOLO dependency)
pyyaml>=5.3.1                 # Config parsing (YOLO dependency)
requests>=2.23.0              # HTTP (model download)
psutil>=5.8.0                 # System monitoring
```

---

## 9. System Requirements

| Requirement | Minimum | Recommended |
|---|---|---|
| **OS** | Windows 10 (64-bit) | Windows 11 |
| **Python** | 3.9 | 3.11 |
| **RAM** | 4 GB | 8 GB |
| **CPU** | Dual-core | Quad-core |
| **GPU** | Not required | NVIDIA CUDA (optional, for faster inference) |
| **Camera** | Any USB/built-in webcam | 720p+ webcam |
| **Storage** | ~2 GB (with models + venv) | — |

---

## 10. Key Design Decisions

| Decision | Rationale |
|---|---|
| **YOLOv8m over YOLOv8n** | Nano model had too many false positives (cat/dog when seeing a person). Medium model provides 90%+ accuracy on common objects. |
| **Fresh pyttsx3 engine per utterance** | Windows SAPI5 has a known bug where `runAndWait()` hangs on subsequent calls. Recreating the engine per call eliminates this entirely. |
| **Queue capped at 2 items** | Prevents voice from falling behind reality. Old stale announcements are dropped so speech always matches the current view. |
| **Consistency filter (streak ≥ 2)** | Eliminates 1-frame false positives. An object must appear in 2+ consecutive frames before being announced. |
| **Confidence threshold 0.65** | High threshold ensures only correct detections are announced. Reduces false positive rate to near zero. |
| **PySide6 over Tkinter/PyQt** | Modern Qt bindings with LGPL license, professional widget set, native look, high-DPI support. |
| **SQLite over files/JSON** | ACID-compliant, zero-config, thread-safe with WAL mode, built into Python stdlib. |
| **Offline-first design** | All AI models run locally. No internet required after initial model download. |
| **Modular architecture** | Each subsystem (AI, voice, UI, database) is independent — can be tested, replaced, or upgraded independently. |

---

## 11. Performance Characteristics

| Metric | Value |
|---|---|
| **Detection FPS** | ~5-8 FPS on CPU (yolov8m), ~15-20 FPS on GPU |
| **Camera FPS** | 30 FPS (preview), detection runs every 2nd frame |
| **Speech Latency** | ~200ms from detection to voice output |
| **Model Load Time** | ~3-4 seconds on startup |
| **Memory Usage** | ~800 MB–1.2 GB (model + frame buffers) |
| **Database Size** | <1 MB for 5000 records |

---

*VisionMate AI v1.0.0 — Built with Python, YOLOv8, PySide6, and pyttsx3*
