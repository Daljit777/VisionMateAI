"""
VisionMate AI - Application Settings
=====================================
Centralized configuration for all application modules.
"""

import os
from pathlib import Path

# ─── Base Paths ───────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
MODELS_DIR = BASE_DIR / "models"
DATABASE_DIR = BASE_DIR / "database"
LOGS_DIR = BASE_DIR / "logs"

# Ensure directories exist
for d in [ASSETS_DIR, MODELS_DIR, DATABASE_DIR, LOGS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ─── Application Metadata ─────────────────────────────────────────────────────
APP_NAME = "VisionMate AI"
APP_VERSION = "1.0.0"
APP_AUTHOR = "VisionMate Team"
APP_DESCRIPTION = "AI-Powered Accessibility Assistant for Visually Impaired Users"

# ─── Camera Settings ──────────────────────────────────────────────────────────
CAMERA_INDEX = 0
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720
CAMERA_FPS = 30
FRAME_SKIP = 2  # Process every 2nd frame (medium model is heavier)

# ─── YOLO / AI Settings ───────────────────────────────────────────────────────
YOLO_MODEL_NAME = "yolov8m.pt"          # medium model – high accuracy
YOLO_MODEL_PATH = str(MODELS_DIR / YOLO_MODEL_NAME)
YOLO_CONFIDENCE_THRESHOLD = 0.65        # high threshold = only correct detections
YOLO_IOU_THRESHOLD = 0.45
YOLO_MAX_DETECTIONS = 20
YOLO_DEVICE = "cpu"                     # "cuda" if GPU available

# ─── Distance Estimation ──────────────────────────────────────────────────────
# Reference widths (meters) for common objects used in focal-length estimation
KNOWN_WIDTHS = {
    "person": 0.5,
    "car": 1.8,
    "chair": 0.5,
    "bottle": 0.075,
    "laptop": 0.35,
    "cell phone": 0.075,
    "cup": 0.08,
    "book": 0.21,
    "tv": 1.0,
    "almirah": 0.9,
    "wall": 2.0,
    "door": 0.9,
    "window": 1.2,
    "default": 0.3,
}
FOCAL_LENGTH = 700  # Approximate focal length in pixels (calibrate per camera)

# ─── Obstacle Warning Thresholds ──────────────────────────────────────────────
OBSTACLE_CLASSES = [
    "chair", "couch", "dining table", "desk", "bed", "toilet",
    "car", "truck", "bus", "motorcycle", "bicycle",
    "stairs", "door", "wall", "window", "person",
    "potted plant", "fire hydrant", "stop sign", "trash can",
]
OBSTACLE_CLOSE_THRESHOLD = 1.5   # meters – "warning: very close"
OBSTACLE_MEDIUM_THRESHOLD = 3.0  # meters – "obstacle ahead"


# ─── Speech Settings ──────────────────────────────────────────────────────────
TTS_RATE = 185          # words per minute – faster for real-time
TTS_VOLUME = 1.0        # 0.0 to 1.0
TTS_VOICE_GENDER = "female"  # prefer female voice if available

SPEECH_RECOGNITION_TIMEOUT = 5      # seconds to wait for speech
SPEECH_RECOGNITION_PHRASE_LIMIT = 8 # max seconds per phrase

# ─── Language Settings ────────────────────────────────────────────────────────
SUPPORTED_LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "pa": "Punjabi",
}
DEFAULT_LANGUAGE = "en"

# ─── Database Settings ────────────────────────────────────────────────────────
DATABASE_PATH = str(DATABASE_DIR / "visionmate.db")
MAX_HISTORY_RECORDS = 5000

# ─── Voice Command Keywords ───────────────────────────────────────────────────
VOICE_COMMANDS = {
    "describe": ["what is in front of me", "describe surroundings", "what do you see", "describe"],
    "obstacle_mode": ["enable obstacle mode", "obstacle mode", "navigation mode"],
    "detection_mode": ["enable detection mode", "object mode", "detection mode"],
    "stop": ["stop", "pause", "quiet", "silence"],
    "help": ["help", "commands", "what can you do"],
    "history": ["show history", "detection history", "log"],
}

# ─── UI Theme ─────────────────────────────────────────────────────────────────
THEME = {
    "bg_primary": "#0A0E1A",
    "bg_secondary": "#0F1629",
    "bg_panel": "#111827",
    "bg_card": "#1A2235",
    "accent_cyan": "#00D4FF",
    "accent_purple": "#7B2FFF",
    "accent_green": "#00FF88",
    "accent_orange": "#FF6B35",
    "accent_red": "#FF3366",
    "text_primary": "#E8F4FD",
    "text_secondary": "#8BA3C7",
    "text_muted": "#4A6080",
    "border_glow": "#00D4FF40",
    "glass_bg": "#FFFFFF08",
}

# ─── Announcement Cooldown ────────────────────────────────────────────────────
ANNOUNCEMENT_COOLDOWN = 3.0      # seconds between same-object announcements
SCENE_DESCRIPTION_COOLDOWN = 6.0 # seconds between scene descriptions
