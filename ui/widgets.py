"""
VisionMate AI - Premium Custom Widgets
========================================
High-fidelity animated widgets for a professional AI interface.
"""

import math
import time
import random
from typing import Optional

from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QFrame, QSizePolicy, QGraphicsDropShadowEffect,
)
from PySide6.QtCore import Qt, QTimer, QPointF, QRectF
from PySide6.QtGui import (
    QPainter, QColor, QPen, QBrush, QRadialGradient,
    QLinearGradient, QFont, QPixmap, QImage, QPainterPath,
)
import numpy as np


# ─────────────────────────────────────────────────────────────────────────────
#  AI CORE ORB — Premium animated state indicator
# ─────────────────────────────────────────────────────────────────────────────

class AIOrb(QWidget):
    """
    Animated AI status orb with multiple visual layers:
    - Particle ring
    - Breathing core
    - Rotating arc segments
    - State-dependent colors and speed
    """

    IDLE       = "idle"
    LISTENING  = "listening"
    PROCESSING = "processing"
    SPEAKING   = "speaking"
    ALERT      = "alert"

    _COLORS = {
        IDLE:       ("#00B4D8", "#6C2FE8"),
        LISTENING:  ("#00FF88", "#00D4FF"),
        PROCESSING: ("#6C2FE8", "#FF6B35"),
        SPEAKING:   ("#00D4FF", "#00FF88"),
        ALERT:      ("#FF3366", "#FF6B35"),
    }

    def __init__(self, parent=None, size: int = 120):
        super().__init__(parent)
        self._sz = size
        self._state = self.IDLE
        self.setFixedSize(size, size)
        self._t0 = time.time()
        self._particles = [(random.uniform(0, 360), random.uniform(0.7, 1.0)) for _ in range(20)]

        self._timer = QTimer(self)
        self._timer.timeout.connect(self.update)
        self._timer.start(25)

    def set_state(self, s: str):
        self._state = s

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        t = time.time() - self._t0
        cx, cy = self._sz / 2, self._sz / 2
        r = self._sz / 2 - 6

        speed = {"idle": 0.7, "listening": 1.6, "processing": 2.8,
                 "speaking": 1.8, "alert": 3.5}.get(self._state, 1.0)
        pulse = (math.sin(t * speed * math.pi) + 1) / 2
        c1h, c2h = self._COLORS[self._state]
        c1, c2 = QColor(c1h), QColor(c2h)

        # Layer 1: Soft background glow
        bg_grad = QRadialGradient(QPointF(cx, cy), r * 1.5)
        bg_grad.setColorAt(0.0, QColor(c1.red(), c1.green(), c1.blue(), int(25 * pulse)))
        bg_grad.setColorAt(1.0, QColor(0, 0, 0, 0))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(bg_grad))
        p.drawEllipse(QPointF(cx, cy), r * 1.4, r * 1.4)

        # Layer 2: Rotating particle ring
        for angle_off, dist_factor in self._particles:
            angle = math.radians(angle_off + t * 30 * speed)
            pr = r * (0.85 + 0.12 * math.sin(t * 2 + angle_off))
            px = cx + pr * math.cos(angle)
            py = cy + pr * math.sin(angle)
            a = int(100 * pulse * dist_factor)
            p.setBrush(QColor(c1.red(), c1.green(), c1.blue(), a))
            p.drawEllipse(QPointF(px, py), 1.8, 1.8)

        # Layer 3: Thin rotating arcs
        p.save()
        p.translate(cx, cy)
        arc_rect = QRectF(-r + 10, -r + 10, (r - 10) * 2, (r - 10) * 2)
        for i in range(4):
            rot = t * 45 * speed + i * 90
            p.save()
            p.rotate(rot)
            a = int(80 + 60 * pulse)
            pen = QPen(QColor(c1.red(), c1.green(), c1.blue(), a), 1.5)
            pen.setCapStyle(Qt.RoundCap)
            p.setPen(pen)
            p.setBrush(Qt.NoBrush)
            p.drawArc(arc_rect, 0, 35 * 16)
            p.restore()
        p.restore()

        # Layer 4: Main core sphere
        core_r = r * (0.48 + 0.06 * pulse)
        core_grad = QRadialGradient(QPointF(cx - core_r * 0.25, cy - core_r * 0.25), core_r * 1.2)
        c1_bright = QColor(c1)
        c1_bright.setAlpha(220)
        core_grad.setColorAt(0.0, c1_bright)
        core_grad.setColorAt(0.5, c2)
        core_grad.setColorAt(1.0, QColor(c2.red(), c2.green(), c2.blue(), 120))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(core_grad))
        p.drawEllipse(QPointF(cx, cy), core_r, core_r)

        # Layer 5: Inner specular highlight
        spec_grad = QRadialGradient(QPointF(cx - core_r * 0.3, cy - core_r * 0.35), core_r * 0.45)
        spec_grad.setColorAt(0, QColor(255, 255, 255, int(70 * pulse)))
        spec_grad.setColorAt(1, QColor(255, 255, 255, 0))
        p.setBrush(QBrush(spec_grad))
        p.drawEllipse(QPointF(cx, cy), core_r, core_r)

        # Layer 6: Wave bars for speaking/listening
        if self._state in (self.SPEAKING, self.LISTENING):
            n = 9
            bw, gap = 2.5, 4
            total = n * (bw + gap) - gap
            sx = cx - total / 2
            for i in range(n):
                ph = t * 5 * speed + i * 0.7
                h = core_r * 0.2 + core_r * 0.6 * (math.sin(ph) + 1) / 2
                a = int(180 + 40 * pulse)
                p.setBrush(QColor(c1.red(), c1.green(), c1.blue(), a))
                p.drawRoundedRect(int(sx + i * (bw + gap)), int(cy - h / 2), int(bw), int(h), 1.5, 1.5)

        p.end()


# ─────────────────────────────────────────────────────────────────────────────
#  STAT CARD — Minimal premium stat display
# ─────────────────────────────────────────────────────────────────────────────

class StatCard(QFrame):
    def __init__(self, icon: str, title: str, value: str = "0",
                 accent: str = "#00D4FF", parent=None):
        super().__init__(parent)
        self._accent = accent
        self.setObjectName("stat_card")
        self.setMinimumHeight(95)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(4)

        top = QHBoxLayout()
        top.setSpacing(8)
        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet(f"font-size: 18px; color: {accent}; background: transparent;")
        top.addWidget(icon_lbl)
        title_lbl = QLabel(title.upper())
        title_lbl.setStyleSheet(
            f"color: #3D5A80; font-size: 9px; font-weight: 700; "
            f"letter-spacing: 2px; background: transparent;"
        )
        top.addWidget(title_lbl)
        top.addStretch()
        layout.addLayout(top)

        self._val_lbl = QLabel(value)
        self._val_lbl.setStyleSheet(
            f"font-size: 28px; font-weight: 800; color: {accent}; "
            f"background: transparent; letter-spacing: -0.5px;"
        )
        layout.addWidget(self._val_lbl)

    def set_value(self, val: str):
        self._val_lbl.setText(val)

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        # Subtle top glow line
        g = QLinearGradient(0, 0, self.width(), 0)
        g.setColorAt(0.0, QColor(0, 0, 0, 0))
        g.setColorAt(0.5, QColor(self._accent))
        g.setColorAt(1.0, QColor(0, 0, 0, 0))
        pen = QPen(QBrush(g), 1)
        painter.setPen(pen)
        painter.drawLine(20, 0, self.width() - 20, 0)
        painter.end()


# ─────────────────────────────────────────────────────────────────────────────
#  CAMERA DISPLAY
# ─────────────────────────────────────────────────────────────────────────────

class CameraLabel(QLabel):
    """Displays OpenCV BGR frames, scaled to fill."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("camera_label")
        self.setAlignment(Qt.AlignCenter)
        self.setMinimumSize(480, 320)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self._show_placeholder()

    def _show_placeholder(self):
        w, h = 800, 450
        img = QImage(w, h, QImage.Format_RGB888)
        img.fill(QColor("#020510"))
        p = QPainter(img)
        p.setRenderHint(QPainter.Antialiasing)
        # Subtle grid
        pen = QPen(QColor(0, 212, 255, 8))
        p.setPen(pen)
        for x in range(0, w, 50):
            p.drawLine(x, 0, x, h)
        for y in range(0, h, 50):
            p.drawLine(0, y, w, y)
        # Center crosshair
        cx, cy = w // 2, h // 2
        ch_pen = QPen(QColor(0, 212, 255, 30), 1)
        p.setPen(ch_pen)
        p.drawLine(cx - 40, cy, cx + 40, cy)
        p.drawLine(cx, cy - 40, cx, cy + 40)
        p.drawEllipse(QPointF(cx, cy), 25, 25)
        # Text
        p.setPen(QColor("#2D4260"))
        p.setFont(QFont("Segoe UI", 12, QFont.DemiBold))
        p.drawText(img.rect(), Qt.AlignCenter, "Initialising Camera…")
        p.end()
        self.setPixmap(QPixmap.fromImage(img))

    def update_frame(self, frame: np.ndarray):
        try:
            rgb = frame[:, :, ::-1].copy()
            h, w, ch = rgb.shape
            qimg = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888)
            pix = QPixmap.fromImage(qimg)
            scaled = pix.scaled(self.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.setPixmap(scaled)
        except Exception:
            pass


# ─────────────────────────────────────────────────────────────────────────────
#  DETECTION FEED — individual detection entries
# ─────────────────────────────────────────────────────────────────────────────

class DetectionEntry(QFrame):
    """Single detection item with icon, label, confidence, distance."""

    def __init__(self, label: str, conf: float, distance: Optional[float],
                 position: str, is_obstacle: bool, parent=None):
        super().__init__(parent)
        self.setObjectName("feed_item")
        self.setMinimumHeight(56)

        # Main vertical layout to stack row 1 and row 2 beautifully
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(12, 6, 12, 6)
        main_layout.setSpacing(4)

        # Row 1: Icon, Name, Distance, Confidence
        row1 = QHBoxLayout()
        row1.setContentsMargins(0, 0, 0, 0)
        row1.setSpacing(8)

        accent = "#FF3366" if is_obstacle else "#00D4FF"
        icon = "⚠️" if is_obstacle else "🎯"

        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet(f"color: {accent}; font-size: 13px; background: transparent;")
        icon_lbl.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        row1.addWidget(icon_lbl)

        name_lbl = QLabel(label.capitalize())
        name_lbl.setStyleSheet(
            "color: #D4E0F7; font-size: 12px; font-weight: 700; background: transparent;"
        )
        row1.addWidget(name_lbl)
        
        row1.addStretch()

        if distance:
            dist_lbl = QLabel(f"{distance:.1f}m")
            dist_lbl.setStyleSheet(
                f"color: {accent}; font-size: 11px; font-weight: 700; background: transparent;"
            )
            row1.addWidget(dist_lbl)

        conf_lbl = QLabel(f"{conf:.0%}")
        conf_lbl.setStyleSheet(
            "color: #3D5A80; font-size: 10px; font-weight: 600; background: transparent;"
        )
        row1.addWidget(conf_lbl)

        main_layout.addLayout(row1)

        # Row 2: Position info & Warnings
        row2 = QHBoxLayout()
        row2.setContentsMargins(0, 0, 0, 0)
        row2.setSpacing(6)

        pos_icon = QLabel("📍")
        pos_icon.setStyleSheet("font-size: 9px; background: transparent; color: #5A7AA0;")
        row2.addWidget(pos_icon)

        pos_lbl = QLabel(position)
        pos_lbl.setStyleSheet(
            "color: #5A7AA0; font-size: 10px; font-weight: 500; background: transparent;"
        )
        row2.addWidget(pos_lbl)
        row2.addStretch()

        if is_obstacle and distance and distance < 1.5:
            warn_lbl = QLabel("CRITICAL")
            warn_lbl.setStyleSheet(
                "color: #FF3366; font-size: 8px; font-weight: 800; "
                "background: rgba(255, 51, 102, 0.12); border-radius: 4px; padding: 1px 4px;"
            )
            row2.addWidget(warn_lbl)

        main_layout.addLayout(row2)


class DetectionFeed(QWidget):
    """Scrollable list of recent detections, auto-pruned."""

    MAX_ITEMS = 25

    def __init__(self, parent=None):
        super().__init__(parent)
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(3)
        self._layout.addStretch()
        self._items: list = []

    def add_detection(self, label: str, confidence: float,
                      distance: Optional[float], position: str,
                      is_obstacle: bool = False):
        entry = DetectionEntry(label, confidence, distance, position, is_obstacle)
        self._layout.insertWidget(0, entry)
        self._items.insert(0, entry)
        while len(self._items) > self.MAX_ITEMS:
            old = self._items.pop()
            self._layout.removeWidget(old)
            old.deleteLater()

    def clear(self):
        for item in self._items:
            self._layout.removeWidget(item)
            item.deleteLater()
        self._items.clear()


# ─────────────────────────────────────────────────────────────────────────────
#  VOICE WAVE INDICATOR
# ─────────────────────────────────────────────────────────────────────────────

class VoiceWave(QWidget):
    """Smooth animated voice activity waveform."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(40)
        self._n = 16
        self._bars = [0.05] * self._n
        self._targets = [0.05] * self._n
        self._active = False
        self._color = QColor("#00D4FF")
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(40)

    def set_active(self, active: bool, color: str = "#00D4FF"):
        self._active = active
        self._color = QColor(color)

    def _tick(self):
        if self._active:
            self._targets = [random.uniform(0.15, 1.0) for _ in range(self._n)]
        else:
            self._targets = [0.05] * self._n
        # Smooth interpolation
        self._bars = [b + (t - b) * 0.25 for b, t in zip(self._bars, self._targets)]
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        bw = max(3, (w - (self._n + 1) * 3) // self._n)
        total = self._n * bw + (self._n - 1) * 3
        sx = (w - total) / 2
        p.setPen(Qt.NoPen)
        for i, val in enumerate(self._bars):
            bh = max(3, int((h - 10) * val))
            x = int(sx + i * (bw + 3))
            y = (h - bh) // 2
            a = int(100 + 120 * val) if self._active else int(30 + 30 * val)
            c = QColor(self._color.red(), self._color.green(), self._color.blue(), a)
            p.setBrush(c)
            p.drawRoundedRect(x, y, bw, bh, bw / 2, bw / 2)
        p.end()


# ─────────────────────────────────────────────────────────────────────────────
#  GLOW SEPARATOR LINE
# ─────────────────────────────────────────────────────────────────────────────

class GlowSeparator(QWidget):
    def __init__(self, color: str = "#00D4FF", parent=None):
        super().__init__(parent)
        self._color = color
        self.setFixedHeight(1)

    def paintEvent(self, _):
        p = QPainter(self)
        g = QLinearGradient(0, 0, self.width(), 0)
        g.setColorAt(0.0, QColor(0, 0, 0, 0))
        g.setColorAt(0.5, QColor(self._color + "40"))
        g.setColorAt(1.0, QColor(0, 0, 0, 0))
        p.fillRect(self.rect(), QBrush(g))
        p.end()
