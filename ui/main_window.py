"""
VisionMate AI - Main Application Window
=========================================
Premium QMainWindow with sidebar navigation,
stacked pages, and the central orchestration controller.
"""

import logging
import time
from datetime import datetime
from typing import Optional

import cv2
import numpy as np

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QStackedWidget, QFrame,
    QSizePolicy, QSpacerItem,
)
from PySide6.QtCore import Qt, QTimer, Slot
from PySide6.QtGui import QFont, QColor

from ui.styles import STYLESHEET
from ui.widgets import AIOrb, GlowSeparator
from ui.page_detection import DetectionPage
from ui.page_history import HistoryPage
from ui.page_settings import SettingsPage

from ai.detector import ObjectDetector, FrameResult
from ai.camera_worker import CameraWorker
from voice.voice_assistant import VoiceAssistant
from database.db_manager import db
from config.settings import ASSETS_DIR, APP_NAME, APP_VERSION, OBSTACLE_CLOSE_THRESHOLD

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
#  SIDEBAR NAV BUTTON
# ─────────────────────────────────────────────────────────────────────────────

class NavButton(QPushButton):
    def __init__(self, icon: str, text: str, parent=None):
        super().__init__(f"  {icon}   {text}", parent)
        self.setObjectName("nav_btn")
        self.setMinimumHeight(46)
        self.setCursor(Qt.PointingHandCursor)
        self._active = False

    def set_active(self, active: bool):
        self._active = active
        self.setProperty("active", "true" if active else "false")
        self.style().unpolish(self)
        self.style().polish(self)


# ─────────────────────────────────────────────────────────────────────────────
#  MAIN WINDOW
# ─────────────────────────────────────────────────────────────────────────────

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME}  —  v{APP_VERSION}")
        self.setMinimumSize(1200, 720)
        self.resize(1440, 860)
        self.setStyleSheet(STYLESHEET)

        # Subsystems
        self._detector = ObjectDetector()
        self._voice    = VoiceAssistant()
        self._cam_worker: Optional[CameraWorker] = None
        self._current_mode = "detection"
        self._last_save = 0.0
        self._snap_dir = ASSETS_DIR / "snapshots"
        self._snap_dir.mkdir(exist_ok=True)

        # Consistency filter: only announce objects seen 3+ consecutive frames
        self._label_streak: dict = {}  # label → consecutive frame count
        self._STREAK_THRESHOLD = 2

        self._build_ui()
        self._connect()
        self._start_camera()

        QTimer.singleShot(2500, self._voice.greet)

    # ═══════════════════════════════════════════════════════════════════════
    #  UI BUILD
    # ═══════════════════════════════════════════════════════════════════════
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Sidebar
        root.addWidget(self._build_sidebar())

        # Main content
        right_col = QVBoxLayout()
        right_col.setContentsMargins(0, 0, 0, 0)
        right_col.setSpacing(0)

        # Top bar
        right_col.addWidget(self._build_topbar())

        # Stacked pages
        self._stack = QStackedWidget()
        self._page_detection = DetectionPage()
        self._page_history   = HistoryPage()
        self._page_settings  = SettingsPage()
        self._stack.addWidget(self._page_detection)
        self._stack.addWidget(self._page_history)
        self._stack.addWidget(self._page_settings)
        right_col.addWidget(self._stack, stretch=1)

        # Status bar
        right_col.addWidget(self._build_statusbar())

        root.addLayout(right_col, stretch=1)

    # ─── Sidebar ──────────────────────────────────────────────────────────
    def _build_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(210)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Logo
        logo_area = QWidget()
        logo_area.setStyleSheet("background: transparent;")
        logo_area.setFixedHeight(80)
        logo_lay = QVBoxLayout(logo_area)
        logo_lay.setContentsMargins(20, 18, 20, 8)
        logo_lay.setSpacing(2)

        lbl_icon = QLabel("👁")
        lbl_icon.setObjectName("sidebar_logo_icon")
        logo_lay.addWidget(lbl_icon)

        lbl_name = QLabel(APP_NAME)
        lbl_name.setObjectName("sidebar_app_name")
        logo_lay.addWidget(lbl_name)

        lbl_sub = QLabel("ACCESSIBILITY AI")
        lbl_sub.setObjectName("sidebar_app_sub")
        logo_lay.addWidget(lbl_sub)

        layout.addWidget(logo_area)
        layout.addWidget(GlowSeparator("#00D4FF"))

        # Navigation
        nav = QWidget()
        nav.setStyleSheet("background: transparent;")
        nav_lay = QVBoxLayout(nav)
        nav_lay.setContentsMargins(0, 14, 0, 14)
        nav_lay.setSpacing(2)

        self._nav_btns = []
        pages = [("🎯", "Detection", 0), ("📋", "History", 1), ("⚙️", "Settings", 2)]
        for icon, label, idx in pages:
            btn = NavButton(icon, label)
            btn.clicked.connect(lambda _, i=idx: self._navigate(i))
            nav_lay.addWidget(btn)
            self._nav_btns.append(btn)

        self._nav_btns[0].set_active(True)
        nav_lay.addStretch()
        layout.addWidget(nav, stretch=1)

        # Bottom status
        layout.addWidget(GlowSeparator("#6C2FE8"))
        bottom = QWidget()
        bottom.setStyleSheet("background: transparent;")
        bot_lay = QVBoxLayout(bottom)
        bot_lay.setContentsMargins(18, 10, 18, 16)
        bot_lay.setSpacing(4)

        status_row = QHBoxLayout()
        status_row.setSpacing(6)
        dot = QLabel("●")
        dot.setObjectName("sidebar_status_dot")
        status_row.addWidget(dot)
        self._status_text = QLabel("SYSTEM READY")
        self._status_text.setObjectName("sidebar_status_text")
        status_row.addWidget(self._status_text)
        status_row.addStretch()
        bot_lay.addLayout(status_row)

        ver = QLabel(f"v{APP_VERSION}")
        ver.setObjectName("sidebar_version")
        bot_lay.addWidget(ver)

        layout.addWidget(bottom)
        return sidebar

    # ─── Top Bar ──────────────────────────────────────────────────────────
    def _build_topbar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("top_bar")
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(20, 0, 20, 0)
        lay.setSpacing(8)

        self._topbar_title = QLabel("Real-Time Detection")
        self._topbar_title.setObjectName("top_bar_title")
        lay.addWidget(self._topbar_title)

        self._topbar_sub = QLabel("AI-Powered Object Detection & Voice Guidance")
        self._topbar_sub.setObjectName("top_bar_subtitle")
        lay.addWidget(self._topbar_sub)

        lay.addStretch()

        self._topbar_time = QLabel("")
        self._topbar_time.setStyleSheet(
            "color: #2D4260; font-size: 11px; font-weight: 600; background: transparent;"
        )
        lay.addWidget(self._topbar_time)

        self._time_timer = QTimer(self)
        self._time_timer.timeout.connect(
            lambda: self._topbar_time.setText(datetime.now().strftime("%H:%M:%S"))
        )
        self._time_timer.start(1000)

        return bar

    # ─── Status Bar ───────────────────────────────────────────────────────
    def _build_statusbar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("status_bar")
        bar.setFixedHeight(28)
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(16, 0, 16, 0)
        lay.setSpacing(12)

        self._sb_left = QLabel("⚡  Initialising…")
        self._sb_left.setStyleSheet("color: #3D5A80; font-size: 10px;")
        lay.addWidget(self._sb_left)
        lay.addStretch()
        self._sb_right = QLabel("")
        self._sb_right.setStyleSheet("color: #1E2D45; font-size: 10px;")
        lay.addWidget(self._sb_right)
        return bar

    # ═══════════════════════════════════════════════════════════════════════
    #  WIRING
    # ═══════════════════════════════════════════════════════════════════════
    def _connect(self):
        p = self._page_detection
        p.mode_changed.connect(self._on_mode)
        p.capture_requested.connect(self._snapshot)
        p.describe_requested.connect(self._describe)
        p.stop_requested.connect(self._voice.stop_speaking)
        self._page_settings.settings_changed.connect(self._apply_settings)

    def _start_camera(self):
        self._cam_worker = CameraWorker(self._detector)
        self._cam_worker.frame_ready.connect(self._page_detection.on_frame)
        self._cam_worker.result_ready.connect(self._on_result)
        self._cam_worker.fps_updated.connect(self._page_detection.on_fps)
        self._cam_worker.status_changed.connect(
            lambda s: self._set_status(f"📷 {s}")
        )
        self._cam_worker.camera_error.connect(
            lambda e: self._set_status(f"❌ {e}")
        )
        self._cam_worker.start()

    # ═══════════════════════════════════════════════════════════════════════
    #  NAVIGATION
    # ═══════════════════════════════════════════════════════════════════════
    def _navigate(self, idx: int):
        self._stack.setCurrentIndex(idx)
        for i, btn in enumerate(self._nav_btns):
            btn.set_active(i == idx)
        titles = ["Real-Time Detection", "Detection History", "Settings"]
        subs   = [
            "AI-Powered Object Detection & Voice Guidance",
            "Browse Past Detections & Statistics",
            "Configure Camera, Voice & AI Parameters",
        ]
        self._topbar_title.setText(titles[idx])
        self._topbar_sub.setText(subs[idx])
        if idx == 1:
            self._page_history.refresh()

    # ═══════════════════════════════════════════════════════════════════════
    #  DETECTION PIPELINE
    # ═══════════════════════════════════════════════════════════════════════
    @Slot(object)
    def _on_result(self, result: FrameResult):
        self._page_detection.on_result(result)

        # Persist (throttled to once per 5s)
        now = time.time()
        if now - self._last_save > 5.0 and result.detections:
            labels = [d.label for d in result.detections]
            avg_c = sum(d.confidence for d in result.detections) / len(result.detections)
            nearest = min((d.distance for d in result.detections if d.distance), default=0)
            db.save_detection(
                objects=labels, mode=self._current_mode,
                scene_desc=result.scene_description,
                confidence=avg_c, distance=nearest,
            )
            self._last_save = now

        # ─── CONSISTENCY FILTER & VOICE ANNOUNCEMENTS ─────────────────
        # Track which labels appear in this frame
        current_labels = {d.label for d in result.detections}

        # Update streak counters
        new_streaks = {}
        for label in current_labels:
            new_streaks[label] = self._label_streak.get(label, 0) + 1
        self._label_streak = new_streaks  # labels NOT in this frame reset to 0

        if result.detections:
            best = max(result.detections, key=lambda d: d.confidence)
            streak = self._label_streak.get(best.label, 0)
            logger.info(
                f"Detected {len(result.detections)} — "
                f"best: {best.label} ({best.confidence:.0%}, streak: {streak})"
            )

        if self._current_mode == "detection" and result.detections:
            # Only announce the best detection IF it's been stable (3+ frames)
            best = max(result.detections, key=lambda d: d.confidence)
            streak = self._label_streak.get(best.label, 0)
            if streak >= self._STREAK_THRESHOLD:
                self._voice.announce_object(
                    best.label, best.confidence, best.distance, best.position
                )

        elif self._current_mode == "obstacle":
            for det in result.obstacle_detections:
                streak = self._label_streak.get(det.label, 0)
                if det.distance and det.distance < 3.0 and streak >= self._STREAK_THRESHOLD:
                    self._voice.announce_obstacle(det.label, det.distance)
                    break

    @Slot(str)
    def _on_mode(self, mode: str):
        self._current_mode = mode
        if self._cam_worker:
            self._cam_worker.set_mode(mode)
        self._set_status(f"Mode: {mode.upper()}")
        self._voice.speak(f"{mode} mode active", priority=True)

    # ─── Actions ──────────────────────────────────────────────────────────
    def _describe(self):
        if not self._cam_worker:
            return
        frame = self._cam_worker.get_current_frame()
        if frame is None:
            self._voice.speak("Camera not available")
            return
        result = self._detector.detect(frame)
        self._voice.announce_scene(result.scene_description)
        self._set_status(f"🗣 {result.scene_description}")

    def _snapshot(self):
        if not self._cam_worker:
            return
        frame = self._cam_worker.get_current_frame()
        if frame is None:
            return
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = self._snap_dir / f"snap_{ts}.jpg"
        cv2.imwrite(str(path), frame)
        self._voice.speak("Snapshot saved")
        self._set_status(f"📸 Saved: {path.name}")

    @Slot(dict)
    def _apply_settings(self, settings: dict):
        if "tts_rate" in settings:
            self._voice.tts.set_rate(settings["tts_rate"])
        if "tts_volume" in settings:
            self._voice.tts.set_volume(settings["tts_volume"] / 100)
        self._voice.speak("Settings saved")

    # ─── Helpers ──────────────────────────────────────────────────────────
    def _set_status(self, msg: str):
        self._sb_left.setText(msg)
        self._sb_right.setText(datetime.now().strftime("%H:%M:%S"))

    # ─── Lifecycle ────────────────────────────────────────────────────────
    def closeEvent(self, event):
        logger.info("Shutting down…")
        if self._cam_worker:
            self._cam_worker.stop()
        self._voice.shutdown()
        db.close()
        event.accept()
