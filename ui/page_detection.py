"""
VisionMate AI - Detection Dashboard Page
==========================================
Premium live detection interface with camera feed,
AI orb, stats, and real-time detection feed.
"""

import time
from typing import Optional

from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel,
    QPushButton, QFrame, QSizePolicy, QScrollArea,
    QSpacerItem,
)
from PySide6.QtCore import Qt, QTimer, Signal, Slot
from PySide6.QtGui import QColor, QFont

import numpy as np

from ui.widgets import AIOrb, StatCard, CameraLabel, DetectionFeed, VoiceWave, GlowSeparator
from ai.detector import FrameResult


class ModeButton(QPushButton):
    """Toggle-style mode button."""

    def __init__(self, text: str, mode: str, parent=None):
        super().__init__(text, parent)
        self._mode = mode
        self._active = False
        self.setObjectName("btn_mode")
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(42)

    def set_active(self, active: bool):
        self._active = active
        self.setProperty("active", "true" if active else "false")
        self.style().unpolish(self)
        self.style().polish(self)


class DetectionPage(QWidget):
    """
    Primary page layout:
    ┌──────────────────────────────────┬──────────────────┐
    │                                  │  AI Orb + State  │
    │       Live Camera Feed           │  Voice Wave      │
    │                                  │  Stats Row       │
    │                                  │  Detection Feed  │
    ├──────────────────────────────────┤                  │
    │  Mode Buttons  |  Actions        │                  │
    └──────────────────────────────────┴──────────────────┘
    """

    mode_changed       = Signal(str)
    capture_requested  = Signal()
    describe_requested = Signal()
    stop_requested     = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._detection_count = 0
        self._fps = 0.0
        self._start_time = time.time()
        self._current_mode = "detection"
        self._build_ui()

        self._clock = QTimer(self)
        self._clock.timeout.connect(self._update_uptime)
        self._clock.start(1000)

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(16, 12, 16, 12)
        root.setSpacing(14)

        # ════════════════════════════════════════════════════
        #  LEFT: Camera + Controls
        # ════════════════════════════════════════════════════
        left = QVBoxLayout()
        left.setSpacing(10)

        # Camera panel
        cam_frame = QFrame()
        cam_frame.setObjectName("camera_container")
        cam_frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        cam_inner = QVBoxLayout(cam_frame)
        cam_inner.setContentsMargins(6, 6, 6, 6)

        # Camera header overlay
        cam_header = QHBoxLayout()
        self._live_badge = QLabel("●  LIVE")
        self._live_badge.setStyleSheet(
            "color: #00FF88; font-size: 10px; font-weight: 700; "
            "letter-spacing: 2px; background: transparent;"
        )
        cam_header.addWidget(self._live_badge)
        cam_header.addStretch()
        self._fps_badge = QLabel("— FPS")
        self._fps_badge.setStyleSheet(
            "color: #3D5A80; font-size: 10px; font-weight: 600; background: transparent;"
        )
        cam_header.addWidget(self._fps_badge)
        cam_inner.addLayout(cam_header)

        self._camera_label = CameraLabel()
        cam_inner.addWidget(self._camera_label, stretch=1)
        left.addWidget(cam_frame, stretch=1)

        # Mode buttons row
        mode_row = QHBoxLayout()
        mode_row.setSpacing(6)

        self._modes: dict[str, ModeButton] = {}
        for text, mode in [("🔍  Detection", "detection"),
                            ("⚠️  Obstacles", "obstacle"),
                            ("⏸  Pause", "idle")]:
            btn = ModeButton(text, mode)
            btn.clicked.connect(lambda _, m=mode: self._select_mode(m))
            mode_row.addWidget(btn)
            self._modes[mode] = btn

        self._modes["detection"].set_active(True)

        # Action buttons
        mode_row.addSpacerItem(QSpacerItem(16, 0))

        btn_describe = QPushButton("🗣  Describe")
        btn_describe.setObjectName("btn_primary")
        btn_describe.setCursor(Qt.PointingHandCursor)
        btn_describe.clicked.connect(self.describe_requested)
        mode_row.addWidget(btn_describe)

        btn_snap = QPushButton("📸")
        btn_snap.setObjectName("btn_icon_round")
        btn_snap.setToolTip("Save snapshot")
        btn_snap.setCursor(Qt.PointingHandCursor)
        btn_snap.clicked.connect(self.capture_requested)
        mode_row.addWidget(btn_snap)

        btn_mute = QPushButton("🔇")
        btn_mute.setObjectName("btn_icon_round")
        btn_mute.setToolTip("Stop voice")
        btn_mute.setCursor(Qt.PointingHandCursor)
        btn_mute.clicked.connect(self.stop_requested)
        mode_row.addWidget(btn_mute)

        left.addLayout(mode_row)

        root.addLayout(left, stretch=5)

        # ════════════════════════════════════════════════════
        #  RIGHT: AI status + feed
        # ════════════════════════════════════════════════════
        right_scroll = QScrollArea()
        right_scroll.setWidgetResizable(True)
        right_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        right_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        right_scroll.setMinimumWidth(300)
        right_scroll.setMaximumWidth(360)

        right_widget = QWidget()
        right_widget.setStyleSheet("background: transparent;")
        right = QVBoxLayout(right_widget)
        right.setContentsMargins(0, 0, 0, 0)
        right.setSpacing(12)
        right_scroll.setWidget(right_widget)

        # AI Orb panel
        orb_panel = QFrame()
        orb_panel.setObjectName("glass_panel")
        orb_lay = QVBoxLayout(orb_panel)
        orb_lay.setContentsMargins(16, 16, 16, 14)
        orb_lay.setSpacing(8)

        self._orb = AIOrb(size=100)
        orb_lay.addWidget(self._orb, alignment=Qt.AlignCenter)

        self._state_label = QLabel("READY")
        self._state_label.setAlignment(Qt.AlignCenter)
        self._state_label.setStyleSheet(
            "color: #00D4FF; font-size: 10px; font-weight: 700; "
            "letter-spacing: 4px; background: transparent;"
        )
        orb_lay.addWidget(self._state_label)

        self._scene_label = QLabel("Point your camera at objects to begin detection")
        self._scene_label.setObjectName("scene_text")
        self._scene_label.setWordWrap(True)
        self._scene_label.setAlignment(Qt.AlignCenter)
        orb_lay.addWidget(self._scene_label)

        right.addWidget(orb_panel)

        # Voice wave
        voice_panel = QFrame()
        voice_panel.setObjectName("glass_panel")
        vp_lay = QVBoxLayout(voice_panel)
        vp_lay.setContentsMargins(12, 8, 12, 8)
        vp_lay.setSpacing(4)
        vp_hdr = QLabel("VOICE")
        vp_hdr.setObjectName("section_header")
        vp_lay.addWidget(vp_hdr)
        self._voice_wave = VoiceWave()
        vp_lay.addWidget(self._voice_wave)
        right.addWidget(voice_panel)

        # Stats
        stats_row = QHBoxLayout()
        stats_row.setSpacing(8)
        self._stat_det = StatCard("🎯", "Detections", "0", "#00D4FF")
        self._stat_fps = StatCard("⚡", "FPS", "—", "#00FF88")
        self._stat_up  = StatCard("⏱", "Uptime", "00:00", "#6C2FE8")
        for c in (self._stat_det, self._stat_fps, self._stat_up):
            stats_row.addWidget(c)
        right.addLayout(stats_row)

        # Detection feed
        feed_hdr = QLabel("LIVE FEED")
        feed_hdr.setObjectName("section_header")
        right.addWidget(feed_hdr)

        self._feed = DetectionFeed()
        right.addWidget(self._feed, stretch=1)

        root.addWidget(right_scroll, stretch=3)

    # ─── Mode Selection ───────────────────────────────────────────────────
    def _select_mode(self, mode: str):
        self._current_mode = mode
        for m, btn in self._modes.items():
            btn.set_active(m == mode)

        state_map = {
            "detection": ("DETECTING", AIOrb.PROCESSING),
            "obstacle":  ("OBSTACLES", AIOrb.ALERT),
            "idle":      ("PAUSED",    AIOrb.IDLE),
        }
        label, orb_state = state_map.get(mode, ("READY", AIOrb.IDLE))
        self._state_label.setText(label)
        self._orb.set_state(orb_state)
        self.mode_changed.emit(mode)

    # ─── Slots ────────────────────────────────────────────────────────────
    @Slot(object)
    def on_result(self, result: FrameResult):
        self._detection_count += len(result.detections)
        self._stat_det.set_value(str(self._detection_count))
        if result.fps > 0:
            self._stat_fps.set_value(f"{result.fps:.0f}")
        if result.scene_description:
            self._scene_label.setText(result.scene_description)
        for det in result.detections:
            self._feed.add_detection(
                det.label, det.confidence, det.distance,
                det.position, det.is_obstacle,
            )

    @Slot(np.ndarray)
    def on_frame(self, frame: np.ndarray):
        self._camera_label.update_frame(frame)

    @Slot(float)
    def on_fps(self, fps: float):
        self._fps = fps
        self._fps_badge.setText(f"{fps:.0f} FPS")

    def set_voice_active(self, active: bool, state: str = "idle"):
        colors = {"listening": "#00FF88", "speaking": "#00D4FF", "processing": "#6C2FE8"}
        self._voice_wave.set_active(active, colors.get(state, "#3D5A80"))
        if state == "speaking":
            self._orb.set_state(AIOrb.SPEAKING)
        elif state == "listening":
            self._orb.set_state(AIOrb.LISTENING)

    def _update_uptime(self):
        e = int(time.time() - self._start_time)
        m, s = divmod(e, 60)
        h, m = divmod(m, 60)
        self._stat_up.set_value(f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}")
