"""
VisionMate AI - History Page
==============================
Browsable log of all detection events with filtering and stats.
"""

from datetime import datetime
from typing import List, Dict, Any

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem,
    QComboBox, QHeaderView, QFrame, QSizePolicy,
)
from PySide6.QtCore import Qt, QTimer, Slot
from PySide6.QtGui import QColor, QFont

from database.db_manager import db
from ui.widgets import StatCard, GlowSeparator


class HistoryPage(QWidget):
    """Detection history browser with stats and table view."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self._load_data()

        # Auto-refresh every 30 seconds
        self._refresh_timer = QTimer(self)
        self._refresh_timer.timeout.connect(self._load_data)
        self._refresh_timer.start(30_000)

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(16)

        # ── Header
        hdr = QHBoxLayout()
        title = QLabel("Detection History")
        title.setObjectName("title_label")
        hdr.addWidget(title)
        hdr.addStretch()
        btn_refresh = QPushButton("🔄  Refresh")
        btn_refresh.setObjectName("btn_primary")
        btn_refresh.clicked.connect(self._load_data)
        btn_clear = QPushButton("🗑  Clear All")
        btn_clear.setObjectName("btn_danger")
        btn_clear.clicked.connect(self._clear_history)
        hdr.addWidget(btn_refresh)
        hdr.addWidget(btn_clear)
        root.addLayout(hdr)

        root.addWidget(GlowSeparator())

        # ── Stat cards
        stats_row = QHBoxLayout()
        stats_row.setSpacing(12)
        self._stat_total  = StatCard("📊", "Total Detections", "0", "#00D4FF")
        self._stat_today  = StatCard("📅", "Today", "0", "#00FF88")
        self._stat_ocr    = StatCard("📄", "OCR Scans", "0", "#7B2FFF")
        self._stat_cmds   = StatCard("🎙", "Voice Commands", "0", "#FF6B35")
        for c in (self._stat_total, self._stat_today, self._stat_ocr, self._stat_cmds):
            stats_row.addWidget(c)
        root.addLayout(stats_row)

        # ── Filters
        filter_row = QHBoxLayout()
        filter_lbl = QLabel("MODE FILTER")
        filter_lbl.setObjectName("section_label")
        filter_row.addWidget(filter_lbl)
        self._mode_combo = QComboBox()
        self._mode_combo.addItems(["All", "detection", "obstacle", "ocr"])
        self._mode_combo.currentTextChanged.connect(self._load_data)
        filter_row.addWidget(self._mode_combo)
        filter_row.addStretch()
        lim_lbl = QLabel("SHOW")
        lim_lbl.setObjectName("section_label")
        filter_row.addWidget(lim_lbl)
        self._limit_combo = QComboBox()
        self._limit_combo.addItems(["50", "100", "200", "500"])
        self._limit_combo.currentTextChanged.connect(self._load_data)
        filter_row.addWidget(self._limit_combo)
        root.addLayout(filter_row)

        # ── Table
        self._table = QTableWidget()
        self._table.setColumnCount(6)
        self._table.setHorizontalHeaderLabels(
            ["Timestamp", "Mode", "Objects Detected", "Scene Description", "Confidence", "Distance"]
        )
        hh = self._table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(2, QHeaderView.Stretch)
        hh.setSectionResizeMode(3, QHeaderView.Stretch)
        hh.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        self._table.setAlternatingRowColors(True)
        self._table.setSelectionBehavior(QTableWidget.SelectRows)
        self._table.verticalHeader().setVisible(False)
        self._table.setEditTriggers(QTableWidget.NoEditTriggers)
        root.addWidget(self._table, stretch=1)

    # ─── Data Loading ─────────────────────────────────────────────────────────
    def _load_data(self):
        # Update stats
        stats = db.get_detection_stats()
        self._stat_total.set_value(str(stats["total_detections"]))
        self._stat_today.set_value(str(stats["today_detections"]))
        self._stat_ocr.set_value(str(stats["ocr_scans"]))
        self._stat_cmds.set_value(str(stats["voice_commands"]))

        # Filters
        mode_txt = self._mode_combo.currentText()
        mode = None if mode_txt == "All" else mode_txt
        limit = int(self._limit_combo.currentText())

        rows: List[Dict[str, Any]] = db.get_detection_history(limit=limit, mode=mode)
        self._table.setRowCount(len(rows))

        for row_idx, rec in enumerate(rows):
            # Format timestamp
            try:
                dt = datetime.fromisoformat(rec["timestamp"])
                ts_str = dt.strftime("%Y-%m-%d %H:%M:%S")
            except Exception:
                ts_str = rec["timestamp"]

            objects = rec.get("objects", [])
            obj_str = ", ".join(objects[:5])
            if len(objects) > 5:
                obj_str += f" +{len(objects) - 5} more"

            mode_str = rec.get("mode", "detection")
            mode_colors = {
                "detection": "#00D4FF",
                "obstacle":  "#FF6B35",
                "ocr":       "#7B2FFF",
            }
            mode_color = mode_colors.get(mode_str, "#8BA3C7")

            conf = rec.get("confidence", 0)
            dist = rec.get("distance", 0)

            cells = [
                ts_str,
                mode_str.upper(),
                obj_str or "—",
                rec.get("scene_desc") or "—",
                f"{conf:.0%}" if conf else "—",
                f"{dist:.1f} m" if dist else "—",
            ]
            for col, val in enumerate(cells):
                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                if col == 1:
                    item.setForeground(QColor(mode_color))
                    f = QFont()
                    f.setBold(True)
                    item.setFont(f)
                self._table.setItem(row_idx, col, item)

    def _clear_history(self):
        # Clear all tables
        conn = db._get_conn()
        conn.execute("DELETE FROM detection_history")
        conn.execute("DELETE FROM ocr_history")
        conn.execute("DELETE FROM voice_commands")
        conn.commit()
        self._load_data()

    def refresh(self):
        self._load_data()
