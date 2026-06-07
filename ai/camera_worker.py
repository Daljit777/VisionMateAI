"""
VisionMate AI - Camera Worker Thread
======================================
Captures frames from webcam, runs detection pipeline,
and emits signals to update the UI without blocking it.
"""

import time
import logging
from typing import Optional

import cv2
import numpy as np
from PySide6.QtCore import QThread, Signal, QMutex, QMutexLocker

from config.settings import (
    CAMERA_INDEX, CAMERA_WIDTH, CAMERA_HEIGHT, CAMERA_FPS, FRAME_SKIP,
    OBSTACLE_CLOSE_THRESHOLD, OBSTACLE_MEDIUM_THRESHOLD,
)
from ai.detector import ObjectDetector, FrameResult

logger = logging.getLogger(__name__)


class CameraWorker(QThread):
    """
    Background QThread that:
    1. Opens the webcam
    2. Captures frames
    3. Runs the detection pipeline (every FRAME_SKIP frames)
    4. Emits signals with annotated frames and detection results
    """

    # Signals
    frame_ready    = Signal(np.ndarray)          # annotated BGR frame
    result_ready   = Signal(object)              # FrameResult
    obstacle_alert = Signal(str, float)          # label, distance
    camera_error   = Signal(str)                 # error message
    fps_updated    = Signal(float)               # current FPS
    status_changed = Signal(str)                 # status text

    def __init__(self, detector: ObjectDetector, parent=None):
        super().__init__(parent)
        self._detector = detector
        self._cap: Optional[cv2.VideoCapture] = None
        self._running = False
        self._paused = False
        self._mutex = QMutex()
        self._mode = "detection"          # "detection" | "obstacle" | "ocr" | "idle"
        self._frame_counter = 0
        self._last_frame: Optional[np.ndarray] = None
        self._camera_index = CAMERA_INDEX

    # ─── Control ──────────────────────────────────────────────────────────────
    def set_mode(self, mode: str):
        with QMutexLocker(self._mutex):
            self._mode = mode

    def pause(self):
        with QMutexLocker(self._mutex):
            self._paused = True

    def resume(self):
        with QMutexLocker(self._mutex):
            self._paused = False

    def stop(self):
        self._running = False
        self.wait(3000)

    def get_current_frame(self) -> Optional[np.ndarray]:
        return self._last_frame

    # ─── Camera Init ──────────────────────────────────────────────────────────
    def _open_camera(self) -> bool:
        self._cap = cv2.VideoCapture(self._camera_index, cv2.CAP_DSHOW)
        if not self._cap.isOpened():
            # Try default backend
            self._cap = cv2.VideoCapture(self._camera_index)
        if not self._cap.isOpened():
            self.camera_error.emit(f"Cannot open camera (index {self._camera_index})")
            return False
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
        self._cap.set(cv2.CAP_PROP_FPS, CAMERA_FPS)
        self._cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # minimize latency
        return True

    # ─── Main Loop ────────────────────────────────────────────────────────────
    def run(self):
        self._running = True
        self.status_changed.emit("Initializing camera...")

        if not self._open_camera():
            self._running = False
            return

        self.status_changed.emit("Camera active")
        logger.info("Camera worker started")

        while self._running:
            with QMutexLocker(self._mutex):
                paused = self._paused
                mode = self._mode

            if paused:
                time.sleep(0.05)
                continue

            ret, frame = self._cap.read()
            if not ret:
                logger.warning("Frame capture failed, retrying...")
                time.sleep(0.1)
                continue

            self._last_frame = frame.copy()
            self._frame_counter += 1

            # Emit raw frame every frame for smooth preview
            if mode == "idle":
                self.frame_ready.emit(frame)
                continue

            # Run detection on every FRAME_SKIP frames
            if self._frame_counter % FRAME_SKIP == 0:
                try:
                    result: FrameResult = self._detector.detect(frame)
                    self.frame_ready.emit(result.annotated_frame)
                    self.result_ready.emit(result)
                    self.fps_updated.emit(result.fps)

                    # Check for obstacle alerts
                    if mode in ("detection", "obstacle"):
                        for det in result.obstacle_detections:
                            if det.distance and det.distance < OBSTACLE_MEDIUM_THRESHOLD:
                                self.obstacle_alert.emit(det.label, det.distance)
                except Exception as e:
                    logger.error(f"Detection error: {e}")
                    self.frame_ready.emit(frame)
            else:
                try:
                    annotated = self._detector.draw_tracked_detections(frame)
                    self.frame_ready.emit(annotated)
                except Exception:
                    self.frame_ready.emit(frame)

        if self._cap:
            self._cap.release()
        logger.info("Camera worker stopped")
