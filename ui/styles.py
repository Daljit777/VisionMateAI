"""
VisionMate AI - Premium UI Stylesheet
=======================================
Dark glassmorphism theme with neon accents, depth, and polish.
"""

STYLESHEET = """
/* ═══════════════════════════════════════════════════════════════
   GLOBAL BASE
═══════════════════════════════════════════════════════════════ */
* {
    font-family: "Segoe UI", "Inter", sans-serif;
}

QWidget {
    background-color: #050816;
    color: #D4E0F7;
    font-size: 13px;
}

QMainWindow {
    background-color: #050816;
}

/* ═══════════════════════════════════════════════════════════════
   SIDEBAR
═══════════════════════════════════════════════════════════════ */
#sidebar {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #0B1026, stop:0.5 #080D1F, stop:1 #050816);
    border-right: 1px solid rgba(0, 212, 255, 0.08);
}

#sidebar_logo_icon {
    color: #00D4FF;
    font-size: 36px;
    background: transparent;
}

#sidebar_app_name {
    color: #FFFFFF;
    font-size: 17px;
    font-weight: 800;
    letter-spacing: 1.5px;
    background: transparent;
}

#sidebar_app_sub {
    color: #3D5A80;
    font-size: 9px;
    font-weight: 600;
    letter-spacing: 5px;
    text-transform: uppercase;
    background: transparent;
}

/* NAV BUTTONS */
QPushButton#nav_btn {
    background: transparent;
    color: #5A7AA0;
    border: none;
    border-radius: 12px;
    padding: 13px 18px;
    text-align: left;
    font-size: 13px;
    font-weight: 600;
    margin: 2px 10px;
}
QPushButton#nav_btn:hover {
    background: rgba(0, 212, 255, 0.06);
    color: #A0C4E8;
}
QPushButton#nav_btn[active="true"] {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(0, 212, 255, 0.15), stop:1 rgba(123, 47, 255, 0.08));
    color: #00D4FF;
    font-weight: 700;
    border-left: 3px solid #00D4FF;
}

#sidebar_status_dot {
    color: #00FF88;
    font-size: 8px;
    background: transparent;
}
#sidebar_status_text {
    color: #3D5A80;
    font-size: 10px;
    background: transparent;
    font-weight: 600;
}
#sidebar_version {
    color: #1E2D45;
    font-size: 9px;
    background: transparent;
}

/* ═══════════════════════════════════════════════════════════════
   TOP BAR
═══════════════════════════════════════════════════════════════ */
#top_bar {
    background: rgba(8, 13, 31, 0.85);
    border-bottom: 1px solid rgba(0, 212, 255, 0.06);
    min-height: 52px;
    max-height: 52px;
}
#top_bar_title {
    color: #FFFFFF;
    font-size: 15px;
    font-weight: 700;
    letter-spacing: 0.5px;
    background: transparent;
}
#top_bar_subtitle {
    color: #3D5A80;
    font-size: 10px;
    background: transparent;
    font-weight: 500;
}

/* ═══════════════════════════════════════════════════════════════
   GLASS PANELS
═══════════════════════════════════════════════════════════════ */
#glass_panel {
    background: rgba(10, 15, 35, 0.65);
    border: 1px solid rgba(0, 212, 255, 0.08);
    border-radius: 18px;
}

#glass_panel_bright {
    background: rgba(15, 22, 50, 0.75);
    border: 1px solid rgba(0, 212, 255, 0.12);
    border-radius: 18px;
}

/* ═══════════════════════════════════════════════════════════════
   CAMERA FEED
═══════════════════════════════════════════════════════════════ */
#camera_container {
    background: #020510;
    border: 1px solid rgba(0, 212, 255, 0.12);
    border-radius: 20px;
}

#camera_label {
    background: #020510;
    border-radius: 16px;
}

#camera_overlay_badge {
    background: rgba(0, 0, 0, 0.55);
    border: 1px solid rgba(0, 212, 255, 0.2);
    border-radius: 10px;
    padding: 4px 12px;
    color: #00D4FF;
    font-size: 11px;
    font-weight: 700;
}

/* ═══════════════════════════════════════════════════════════════
   STAT CARDS
═══════════════════════════════════════════════════════════════ */
#stat_card {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 rgba(12, 18, 40, 0.8), stop:1 rgba(8, 13, 30, 0.6));
    border: 1px solid rgba(0, 212, 255, 0.1);
    border-radius: 16px;
    padding: 14px 18px;
}

/* ═══════════════════════════════════════════════════════════════
   ACTION BUTTONS
═══════════════════════════════════════════════════════════════ */
#btn_primary {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #00B4D8, stop:1 #6C2FE8);
    color: #FFFFFF;
    border-radius: 14px;
    padding: 13px 28px;
    font-size: 13px;
    font-weight: 700;
    border: none;
    letter-spacing: 0.3px;
}
#btn_primary:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #22C8EC, stop:1 #8B4FFF);
}
#btn_primary:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #0090B0, stop:1 #5020C0);
}

#btn_mode {
    background: rgba(255, 255, 255, 0.04);
    color: #5A7AA0;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 14px;
    padding: 12px 20px;
    font-size: 12px;
    font-weight: 600;
}
#btn_mode:hover {
    background: rgba(0, 212, 255, 0.08);
    color: #A0C4E8;
    border-color: rgba(0, 212, 255, 0.2);
}
#btn_mode[active="true"] {
    background: rgba(0, 212, 255, 0.12);
    color: #00D4FF;
    border: 1px solid rgba(0, 212, 255, 0.35);
}

#btn_danger {
    background: rgba(255, 51, 102, 0.12);
    color: #FF5580;
    border: 1px solid rgba(255, 51, 102, 0.2);
    border-radius: 14px;
    padding: 12px 20px;
    font-size: 12px;
    font-weight: 600;
}
#btn_danger:hover {
    background: rgba(255, 51, 102, 0.22);
    border-color: rgba(255, 51, 102, 0.4);
}

#btn_icon_round {
    background: rgba(255, 255, 255, 0.04);
    color: #5A7AA0;
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 22px;
    min-width: 44px;
    max-width: 44px;
    min-height: 44px;
    max-height: 44px;
    font-size: 18px;
}
#btn_icon_round:hover {
    background: rgba(0, 212, 255, 0.1);
    color: #00D4FF;
    border-color: rgba(0, 212, 255, 0.25);
}

/* ═══════════════════════════════════════════════════════════════
   DETECTION FEED
═══════════════════════════════════════════════════════════════ */
#feed_container {
    background: transparent;
    border: none;
}

#feed_item {
    background: rgba(12, 18, 40, 0.5);
    border: 1px solid rgba(0, 212, 255, 0.06);
    border-radius: 12px;
    padding: 8px 12px;
    margin: 3px 0;
}

/* ═══════════════════════════════════════════════════════════════
   LABELS
═══════════════════════════════════════════════════════════════ */
#section_header {
    color: #3D5A80;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 3px;
    text-transform: uppercase;
    background: transparent;
}

#value_big {
    font-size: 32px;
    font-weight: 800;
    background: transparent;
    letter-spacing: -0.5px;
}

#label_muted {
    color: #2D4260;
    font-size: 11px;
    background: transparent;
}

#label_info {
    color: #5A7AA0;
    font-size: 12px;
    background: transparent;
}

#scene_text {
    color: #8BA3C7;
    font-size: 12px;
    background: transparent;
    line-height: 1.5;
}

/* ═══════════════════════════════════════════════════════════════
   SCROLLBARS
═══════════════════════════════════════════════════════════════ */
QScrollBar:vertical {
    background: transparent;
    width: 5px;
    border-radius: 2px;
}
QScrollBar::handle:vertical {
    background: rgba(0, 212, 255, 0.15);
    border-radius: 2px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background: rgba(0, 212, 255, 0.3);
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar:horizontal {
    background: transparent;
    height: 5px;
}
QScrollBar::handle:horizontal {
    background: rgba(0, 212, 255, 0.15);
    border-radius: 2px;
}

/* ═══════════════════════════════════════════════════════════════
   HISTORY TABLE
═══════════════════════════════════════════════════════════════ */
QTableWidget {
    background: rgba(5, 8, 22, 0.9);
    alternate-background-color: rgba(10, 15, 35, 0.6);
    color: #D4E0F7;
    gridline-color: rgba(0, 212, 255, 0.04);
    border: 1px solid rgba(0, 212, 255, 0.08);
    border-radius: 14px;
    font-size: 12px;
    selection-background-color: rgba(0, 212, 255, 0.1);
    outline: none;
}
QTableWidget::item {
    padding: 10px 14px;
    border: none;
}
QHeaderView::section {
    background: rgba(10, 15, 35, 0.9);
    color: #3D5A80;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
    padding: 12px 14px;
    border: none;
    border-bottom: 1px solid rgba(0, 212, 255, 0.08);
    text-transform: uppercase;
}

/* ═══════════════════════════════════════════════════════════════
   SETTINGS CONTROLS
═══════════════════════════════════════════════════════════════ */
QSlider::groove:horizontal {
    background: rgba(20, 30, 60, 0.8);
    height: 4px;
    border-radius: 2px;
}
QSlider::handle:horizontal {
    background: #00D4FF;
    width: 16px;
    height: 16px;
    margin: -6px 0;
    border-radius: 8px;
    border: 2px solid #050816;
}
QSlider::sub-page:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #00B4D8, stop:1 #6C2FE8);
    border-radius: 2px;
}

QComboBox {
    background: rgba(10, 15, 35, 0.8);
    color: #D4E0F7;
    border: 1px solid rgba(0, 212, 255, 0.12);
    border-radius: 10px;
    padding: 8px 14px;
    font-size: 12px;
}
QComboBox:hover { border-color: rgba(0, 212, 255, 0.3); }
QComboBox::drop-down { border: none; width: 24px; }
QComboBox QAbstractItemView {
    background: rgba(10, 15, 35, 0.95);
    color: #D4E0F7;
    border: 1px solid rgba(0, 212, 255, 0.15);
    selection-background-color: rgba(0, 212, 255, 0.15);
    border-radius: 10px;
    padding: 4px;
}

QCheckBox {
    color: #5A7AA0;
    font-size: 12px;
    spacing: 10px;
}
QCheckBox::indicator {
    width: 20px;
    height: 20px;
    border-radius: 6px;
    border: 2px solid rgba(0, 212, 255, 0.15);
    background: rgba(10, 15, 35, 0.6);
}
QCheckBox::indicator:checked {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #00B4D8, stop:1 #6C2FE8);
    border-color: #00B4D8;
}
QCheckBox:hover { color: #A0C4E8; }

QSpinBox {
    background: rgba(10, 15, 35, 0.8);
    color: #00D4FF;
    border: 1px solid rgba(0, 212, 255, 0.12);
    border-radius: 8px;
    padding: 6px 10px;
    font-weight: 700;
    font-size: 12px;
}

/* ═══════════════════════════════════════════════════════════════
   TOOLTIPS
═══════════════════════════════════════════════════════════════ */
QToolTip {
    background: rgba(10, 15, 35, 0.95);
    color: #D4E0F7;
    border: 1px solid rgba(0, 212, 255, 0.2);
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 11px;
}

/* ═══════════════════════════════════════════════════════════════
   STATUS BAR
═══════════════════════════════════════════════════════════════ */
#status_bar {
    background: rgba(5, 8, 22, 0.95);
    border-top: 1px solid rgba(0, 212, 255, 0.05);
    min-height: 26px;
}
"""
