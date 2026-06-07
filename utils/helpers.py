"""
VisionMate AI - Utility Helpers
=================================
Shared utility functions used across modules.
"""

import os
import sys
import cv2
import logging
import platform
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple

import numpy as np

logger = logging.getLogger(__name__)


def get_camera_list() -> list:
    """Probe available camera indices (0–9)."""
    available = []
    for i in range(10):
        cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
        if cap.isOpened():
            ret, _ = cap.read()
            if ret:
                available.append(i)
            cap.release()
    return available


def resize_keep_aspect(
    frame: np.ndarray, target_w: int, target_h: int
) -> np.ndarray:
    """Resize frame to fit within target dimensions, preserving aspect ratio."""
    h, w = frame.shape[:2]
    scale = min(target_w / w, target_h / h)
    new_w, new_h = int(w * scale), int(h * scale)
    return cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)


def draw_overlay_text(
    frame: np.ndarray, text: str,
    position: Tuple[int, int] = (10, 30),
    color: Tuple[int, int, int] = (0, 212, 255),
    scale: float = 0.7,
    thickness: int = 2,
) -> np.ndarray:
    """Draw text with a dark background for readability."""
    font = cv2.FONT_HERSHEY_SIMPLEX
    (tw, th), _ = cv2.getTextSize(text, font, scale, thickness)
    x, y = position
    cv2.rectangle(frame, (x - 4, y - th - 6), (x + tw + 4, y + 4), (0, 0, 0), -1)
    cv2.putText(frame, text, (x, y), font, scale, color, thickness, cv2.LINE_AA)
    return frame


def format_distance(meters: Optional[float]) -> str:
    if meters is None:
        return "unknown distance"
    if meters < 1.0:
        return f"{int(meters * 100)} centimetres"
    return f"{meters:.1f} metres"


def open_file_explorer(path: str):
    """Open file explorer at the given path (Windows/Linux/macOS)."""
    p = Path(path)
    if platform.system() == "Windows":
        os.startfile(str(p.parent))
    elif platform.system() == "Darwin":
        subprocess.run(["open", str(p.parent)])
    else:
        subprocess.run(["xdg-open", str(p.parent)])


def timestamp_filename(prefix: str, ext: str) -> str:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{ts}.{ext}"
