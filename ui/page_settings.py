"""
VisionMate AI - Settings Page
===============================
User-configurable parameters: camera, voice, AI thresholds, language.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QSlider, QCheckBox, QComboBox,
    QFrame, QScrollArea, QSizePolicy, QSpinBox,
)
from PySide6.QtCore import Qt, Signal

from config.settings import (
    TTS_RATE, TTS_VOLUME, YOLO_CONFIDENCE_THRESHOLD,
    CAMERA_FPS, SUPPORTED_LANGUAGES, DEFAULT_LANGUAGE,
    CAMERA_INDEX,
)
from database.db_manager import db
from ui.widgets import GlowSeparator


class SettingsPage(QWidget):
    """Settings page with grouped controls for all subsystems."""

    settings_changed = Signal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self._load_settings()

    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        outer.addWidget(scroll)

        container = QWidget()
        scroll.setWidget(container)
        root = QVBoxLayout(container)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(20)

        title = QLabel("Settings")
        title.setObjectName("title_label")
        root.addWidget(title)
        root.addWidget(GlowSeparator())

        # ── Camera
        root.addWidget(self._section("📷  Camera"))
        cam = self._card()
        cam_layout = QVBoxLayout(cam)
        cam_layout.setSpacing(14)
        self._cam_idx = self._spin_row(cam_layout, "Camera Index", 0, 5, CAMERA_INDEX)
        self._cam_fps = self._slider_row(cam_layout, "Target FPS", 10, 60, CAMERA_FPS)
        root.addWidget(cam)

        # ── AI Detection
        root.addWidget(self._section("🤖  AI Detection"))
        ai = self._card()
        ai_layout = QVBoxLayout(ai)
        ai_layout.setSpacing(14)
        self._conf_thresh = self._slider_row(
            ai_layout, "Confidence Threshold (%)", 10, 95,
            int(YOLO_CONFIDENCE_THRESHOLD * 100), suffix="%"
        )
        self._frame_skip = self._spin_row(ai_layout, "Frame Skip (process every N frames)", 1, 10, 2)
        self._max_dets   = self._spin_row(ai_layout, "Max Detections per Frame", 5, 50, 20)
        root.addWidget(ai)

        # ── Voice
        root.addWidget(self._section("🎙  Voice Assistant"))
        voice = self._card()
        voice_layout = QVBoxLayout(voice)
        voice_layout.setSpacing(14)
        self._tts_rate   = self._slider_row(voice_layout, "Speech Rate (WPM)", 80, 280, TTS_RATE)
        self._tts_vol    = self._slider_row(voice_layout, "Speech Volume (%)", 0, 100, int(TTS_VOLUME * 100), suffix="%")
        self._chk_listen = self._checkbox_row(voice_layout, "Enable Voice Commands (microphone)", True)
        self._chk_announce = self._checkbox_row(voice_layout, "Announce Detections Automatically", True)
        self._chk_obstacle = self._checkbox_row(voice_layout, "Obstacle Warnings", True)
        root.addWidget(voice)

        # ── Language
        root.addWidget(self._section("🌐  Language"))
        lang = self._card()
        lang_layout = QVBoxLayout(lang)
        lang_layout.setSpacing(14)
        row = QHBoxLayout()
        row.addWidget(QLabel("Interface Language"))
        self._lang_combo = QComboBox()
        for code, name in SUPPORTED_LANGUAGES.items():
            self._lang_combo.addItem(name, code)
        row.addStretch()
        row.addWidget(self._lang_combo)
        lang_layout.addLayout(row)
        root.addWidget(lang)

        # ── Display
        root.addWidget(self._section("🖥  Display"))
        disp = self._card()
        disp_layout = QVBoxLayout(disp)
        disp_layout.setSpacing(14)
        self._chk_bbox  = self._checkbox_row(disp_layout, "Show Bounding Boxes", True)
        self._chk_conf  = self._checkbox_row(disp_layout, "Show Confidence Scores", True)
        self._chk_dist  = self._checkbox_row(disp_layout, "Show Distance Estimates", True)
        self._chk_fps   = self._checkbox_row(disp_layout, "Show FPS Counter", True)
        root.addWidget(disp)

        # ── Save button
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_save = QPushButton("💾  Save Settings")
        btn_save.setObjectName("btn_primary")
        btn_save.setMinimumWidth(180)
        btn_save.clicked.connect(self._save_settings)
        btn_row.addWidget(btn_save)
        root.addLayout(btn_row)
        root.addStretch()

    # ─── Widget helpers ───────────────────────────────────────────────────────
    def _section(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setStyleSheet(
            "color: #00D4FF; font-size: 13px; font-weight: 700; "
            "letter-spacing: 1px; background: transparent;"
        )
        return lbl

    def _card(self) -> QFrame:
        card = QFrame()
        card.setObjectName("glass_card")
        card.setStyleSheet("""
            QFrame#glass_card {
                background: #FFFFFF08;
                border: 1px solid #00D4FF22;
                border-radius: 14px;
                padding: 4px;
            }
        """)
        return card

    def _slider_row(self, layout: QVBoxLayout, label: str,
                    min_val: int, max_val: int, default: int,
                    suffix: str = "") -> QSlider:
        row = QHBoxLayout()
        lbl = QLabel(label)
        lbl.setStyleSheet("color: #8BA3C7; font-size: 12px; background: transparent;")
        row.addWidget(lbl)
        row.addStretch()
        val_lbl = QLabel(f"{default}{suffix}")
        val_lbl.setStyleSheet("color: #00D4FF; font-size: 12px; font-weight: 700; min-width: 42px; background: transparent;")
        row.addWidget(val_lbl)
        layout.addLayout(row)
        slider = QSlider(Qt.Horizontal)
        slider.setRange(min_val, max_val)
        slider.setValue(default)
        slider.valueChanged.connect(lambda v: val_lbl.setText(f"{v}{suffix}"))
        layout.addWidget(slider)
        return slider

    def _spin_row(self, layout: QVBoxLayout, label: str,
                  min_val: int, max_val: int, default: int) -> QSpinBox:
        row = QHBoxLayout()
        lbl = QLabel(label)
        lbl.setStyleSheet("color: #8BA3C7; font-size: 12px; background: transparent;")
        row.addWidget(lbl)
        row.addStretch()
        spin = QSpinBox()
        spin.setRange(min_val, max_val)
        spin.setValue(default)
        spin.setStyleSheet("""
            QSpinBox {
                background: #111827; color: #00D4FF;
                border: 1px solid #00D4FF30; border-radius: 6px;
                padding: 4px 8px; font-weight: 700;
            }
        """)
        row.addWidget(spin)
        layout.addLayout(row)
        return spin

    def _checkbox_row(self, layout: QVBoxLayout, label: str, default: bool) -> QCheckBox:
        chk = QCheckBox(label)
        chk.setChecked(default)
        layout.addWidget(chk)
        return chk

    # ─── Persistence ──────────────────────────────────────────────────────────
    def _load_settings(self):
        s = db.get_setting("user_settings", {})
        if not s:
            return
        try:
            self._tts_rate.setValue(s.get("tts_rate", TTS_RATE))
            self._tts_vol.setValue(s.get("tts_volume", int(TTS_VOLUME * 100)))
            self._conf_thresh.setValue(s.get("conf_thresh", int(YOLO_CONFIDENCE_THRESHOLD * 100)))
            self._chk_listen.setChecked(s.get("voice_commands", True))
            self._chk_announce.setChecked(s.get("announce", True))
            self._chk_obstacle.setChecked(s.get("obstacle_warn", True))
        except Exception:
            pass

    def _save_settings(self):
        settings = {
            "tts_rate":      self._tts_rate.value(),
            "tts_volume":    self._tts_vol.value(),
            "conf_thresh":   self._conf_thresh.value(),
            "frame_skip":    self._frame_skip.value(),
            "max_dets":      self._max_dets.value(),
            "voice_commands":self._chk_listen.isChecked(),
            "announce":      self._chk_announce.isChecked(),
            "obstacle_warn": self._chk_obstacle.isChecked(),
            "show_bbox":     self._chk_bbox.isChecked(),
            "show_conf":     self._chk_conf.isChecked(),
            "show_dist":     self._chk_dist.isChecked(),
            "show_fps":      self._chk_fps.isChecked(),
            "language":      self._lang_combo.currentData() or DEFAULT_LANGUAGE,
            "camera_index":  self._cam_idx.value(),
            "camera_fps":    self._cam_fps.value(),
        }
        db.set_setting("user_settings", settings)
        self.settings_changed.emit(settings)

    def get_settings(self) -> dict:
        self._save_settings()
        return db.get_setting("user_settings", {})
