"""
VisionMate AI - YOLOv8 Object Detection Engine
================================================
Real-time object detection with distance estimation,
obstacle classification, and scene understanding.
"""

import time
import logging
import threading
from typing import List, Dict, Optional, Tuple, Any
from pathlib import Path
from dataclasses import dataclass, field

import cv2
import numpy as np

from config.settings import (
    YOLO_MODEL_PATH, YOLO_MODEL_NAME, MODELS_DIR,
    YOLO_CONFIDENCE_THRESHOLD, YOLO_IOU_THRESHOLD, YOLO_MAX_DETECTIONS,
    YOLO_DEVICE, KNOWN_WIDTHS, FOCAL_LENGTH,
    OBSTACLE_CLASSES, OBSTACLE_CLOSE_THRESHOLD, OBSTACLE_MEDIUM_THRESHOLD,
    ANNOUNCEMENT_COOLDOWN, THEME,
)

logger = logging.getLogger(__name__)


# ─── Data Classes ─────────────────────────────────────────────────────────────

@dataclass
class Detection:
    label: str
    confidence: float
    bbox: Tuple[int, int, int, int]    # x1, y1, x2, y2
    distance: Optional[float] = None
    position: str = "ahead"            # "left", "center", "right"
    is_obstacle: bool = False
    track_id: Optional[int] = None

    @property
    def center(self) -> Tuple[int, int]:
        x1, y1, x2, y2 = self.bbox
        return ((x1 + x2) // 2, (y1 + y2) // 2)

    @property
    def area(self) -> int:
        x1, y1, x2, y2 = self.bbox
        return (x2 - x1) * (y2 - y1)


@dataclass
class FrameResult:
    detections: List[Detection] = field(default_factory=list)
    annotated_frame: Optional[np.ndarray] = None
    scene_description: str = ""
    fps: float = 0.0
    timestamp: float = field(default_factory=time.time)

    @property
    def obstacle_detections(self) -> List[Detection]:
        return [d for d in self.detections if d.is_obstacle]

    @property
    def object_labels(self) -> List[str]:
        return [d.label for d in self.detections]


# ─── Detection Engine ─────────────────────────────────────────────────────────

class ObjectDetector:
    """
    YOLOv8-based real-time object detector with:
    - Distance estimation via bounding box geometry
    - Obstacle classification
    - Position estimation (left/center/right)
    - Scene description generation
    - Announcement cooldown to prevent speech spam
    """

    # COCO class colors (HSV-based for visual variety)
    _CLASS_COLORS: Dict[str, Tuple[int, int, int]] = {}

    def __init__(self):
        self._model = None
        self._model_loaded = False
        self._load_error: Optional[str] = None
        self._lock = threading.Lock()
        self._announcement_times: Dict[str, float] = {}
        self._frame_count = 0
        self._fps_timer = time.time()
        self._current_fps = 0.0
        self._tracked_detections = []
        self._load_model()

    # ─── Model Loading ────────────────────────────────────────────────────────
    def _load_model(self):
        """Load YOLOv8 model, downloading if not cached."""
        try:
            from ultralytics import YOLO
            model_path = Path(YOLO_MODEL_PATH)

            if not model_path.exists():
                logger.info(f"Downloading {YOLO_MODEL_NAME} ...")
            self._model = YOLO(str(model_path) if model_path.exists() else YOLO_MODEL_NAME)
            # Warm-up pass
            dummy = np.zeros((640, 640, 3), dtype=np.uint8)
            self._model.predict(dummy, verbose=False, device=YOLO_DEVICE)
            self._model_loaded = True
            logger.info("YOLOv8 model loaded successfully")
        except Exception as e:
            self._load_error = str(e)
            logger.error(f"Failed to load YOLO model: {e}")

    # ─── Distance Estimation ──────────────────────────────────────────────────
    @staticmethod
    def estimate_distance(label: str, bbox_width_px: int) -> Optional[float]:
        """
        Estimate distance using pinhole camera model:
            distance = (real_width * focal_length) / pixel_width
        """
        if bbox_width_px <= 0:
            return None
        real_width = KNOWN_WIDTHS.get(label, KNOWN_WIDTHS["default"])
        distance = (real_width * FOCAL_LENGTH) / bbox_width_px
        return round(max(0.1, min(distance, 20.0)), 1)

    # ─── Position Classification ──────────────────────────────────────────────
    @staticmethod
    def classify_position(center_x: int, frame_width: int) -> str:
        third = frame_width / 3
        if center_x < third:
            return "on your left"
        elif center_x > 2 * third:
            return "on your right"
        return "ahead"

    # ─── Scene Description ────────────────────────────────────────────────────
    @staticmethod
    def generate_scene_description(detections: List[Detection]) -> str:
        """Generate a natural-language scene description."""
        if not detections:
            return "The area appears clear"

        groups: Dict[str, List[str]] = {}
        for d in detections:
            pos = d.position
            groups.setdefault(pos, []).append(d.label)

        parts = []
        position_map = {
            "ahead": "ahead",
            "on your left": "to the left",
            "on your right": "to the right",
        }
        for pos, labels in groups.items():
            unique = list(dict.fromkeys(labels))  # deduplicate, preserve order
            if len(unique) == 1:
                parts.append(f"a {unique[0]} {position_map.get(pos, pos)}")
            elif len(unique) == 2:
                parts.append(f"a {unique[0]} and a {unique[1]} {position_map.get(pos, pos)}")
            else:
                others = ", ".join(unique[:-1])
                parts.append(f"{others}, and a {unique[-1]} {position_map.get(pos, pos)}")

        if parts:
            desc = "There is " + "; ".join(parts)
        else:
            desc = "The area appears clear"
        return desc

    # ─── Color Per Class ──────────────────────────────────────────────────────
    def _get_class_color(self, label: str) -> Tuple[int, int, int]:
        if label not in self._CLASS_COLORS:
            # Deterministic color from hash
            h = hash(label) % 180
            color_hsv = np.uint8([[[h, 220, 255]]])
            color_bgr = cv2.cvtColor(color_hsv, cv2.COLOR_HSV2BGR)[0][0]
            self._CLASS_COLORS[label] = tuple(int(c) for c in color_bgr)
        return self._CLASS_COLORS[label]

    # ─── Announcement Cooldown ────────────────────────────────────────────────
    def should_announce(self, label: str) -> bool:
        now = time.time()
        last = self._announcement_times.get(label, 0)
        if now - last >= ANNOUNCEMENT_COOLDOWN:
            self._announcement_times[label] = now
            return True
        return False

    # ─── Core Inference ───────────────────────────────────────────────────────
    def detect(self, frame: np.ndarray) -> FrameResult:
        """Run inference on a single BGR frame and return FrameResult."""
        result = FrameResult(annotated_frame=frame.copy())

        if not self._model_loaded or self._model is None:
            # Draw error overlay
            cv2.putText(
                result.annotated_frame,
                f"Model not loaded: {self._load_error}",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2,
            )
            return result

        h, w = frame.shape[:2]
        try:
            yolo_results = self._model.predict(
                frame,
                conf=YOLO_CONFIDENCE_THRESHOLD,
                iou=YOLO_IOU_THRESHOLD,
                max_det=YOLO_MAX_DETECTIONS,
                device=YOLO_DEVICE,
                verbose=False,
            )
        except Exception as e:
            logger.error(f"Inference error: {e}")
            return result

        detections: List[Detection] = []

        for r in yolo_results:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                label = self._model.names.get(cls_id, "unknown")
                x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())

                bbox_w = x2 - x1
                distance = self.estimate_distance(label, bbox_w)
                center_x = (x1 + x2) // 2
                position = self.classify_position(center_x, w)
                is_obstacle = label.lower() in OBSTACLE_CLASSES

                det = Detection(
                    label=label,
                    confidence=conf,
                    bbox=(x1, y1, x2, y2),
                    distance=distance,
                    position=position,
                    is_obstacle=is_obstacle,
                )
                detections.append(det)

        # ─── Wall & Almirah Heuristic Detection ──────────────────────────────
        # 1. Map 'refrigerator' (YOLO's closest cabinet class) to 'almirah'
        for det in detections:
            if det.label == "refrigerator":
                det.label = "almirah"
                det.is_obstacle = True
                det.distance = self.estimate_distance("almirah", det.bbox[2] - det.bbox[0])

        # 2. Wall detection via Hough vertical lines
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            edges = cv2.Canny(blurred, 50, 150)
            
            # Detect lines
            lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=100, minLineLength=int(h * 0.45), maxLineGap=20)
            
            left_wall_x = -1
            right_wall_x = -1
            
            if lines is not None:
                for line in lines:
                    x1_l, y1_l, x2_l, y2_l = line[0]
                    # Check if line is vertical (dx is very small)
                    dx = abs(x2_l - x1_l)
                    dy = abs(y2_l - y1_l)
                    if dy > 0 and dx / dy < 0.08:  # less than ~5 degrees tilt
                        cx = (x1_l + x2_l) // 2
                        # Left wall boundary
                        if cx < w * 0.25:
                            left_wall_x = max(left_wall_x, cx)
                        # Right wall boundary
                        elif cx > w * 0.75:
                            if right_wall_x == -1:
                                right_wall_x = cx
                            else:
                                right_wall_x = min(right_wall_x, cx)
            
            # Add wall detections if found
            if left_wall_x > 0:
                wall_det = Detection(
                    label="wall",
                    confidence=0.85,
                    bbox=(0, 0, left_wall_x, h),
                    distance=1.8,
                    position="on your left",
                    is_obstacle=True
                )
                if not any(d.label == "wall" and d.position == "on your left" for d in detections):
                    detections.append(wall_det)
                    
            if right_wall_x > 0:
                wall_det = Detection(
                    label="wall",
                    confidence=0.85,
                    bbox=(right_wall_x, 0, w, h),
                    distance=1.8,
                    position="on your right",
                    is_obstacle=True
                )
                if not any(d.label == "wall" and d.position == "on your right" for d in detections):
                    detections.append(wall_det)
        except Exception as e:
            logger.warning(f"Wall detection heuristic error: {e}")

        # 3. Almirah (Cupboard/Cabinet) contour-based detection
        try:
            # We look for large vertical rectangular contours that are not overlapping with other objects
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > (w * h * 0.08):  # Must occupy at least 8% of the screen
                    x_c, y_c, w_c, h_c = cv2.boundingRect(contour)
                    aspect_ratio = h_c / w_c
                    if 1.4 <= aspect_ratio <= 3.2:
                        # Check if it overlaps with any existing detection
                        overlap = False
                        for d in detections:
                            dx1, dy1, dx2, dy2 = d.bbox
                            if not (x_c + w_c < dx1 or x_c > dx2 or y_c + h_c < dy1 or y_c > dy2):
                                overlap = True
                                break
                        
                        if not overlap:
                            almirah_det = Detection(
                                label="almirah",
                                confidence=0.72,
                                bbox=(x_c, y_c, x_c + w_c, y_c + h_c),
                                distance=self.estimate_distance("almirah", w_c),
                                position=self.classify_position(x_c + w_c // 2, w),
                                is_obstacle=True
                            )
                            detections.append(almirah_det)
                            break # Only add one prominent almirah at a time to prevent noise
        except Exception as e:
            logger.warning(f"Almirah detection heuristic error: {e}")

        with self._lock:
            # ─── Temporal Tracker Matching ───────────────────────────────────
            now = time.time()
            new_tracked = []
            matched_tracked_indices = set()
            
            def calculate_iou(box1, box2):
                x1_1, y1_1, x2_1, y2_1 = box1
                x1_2, y1_2, x2_2, y2_2 = box2
                xi1 = max(x1_1, x1_2)
                yi1 = max(y1_1, y1_2)
                xi2 = min(x2_1, x2_2)
                yi2 = min(y2_1, y2_2)
                inter_area = max(0, xi2 - xi1) * max(0, yi2 - yi1)
                box1_area = (x2_1 - x1_1) * (y2_1 - y1_1)
                box2_area = (x2_2 - x1_2) * (y2_2 - y1_2)
                union_area = box1_area + box2_area - inter_area
                if union_area <= 0:
                    return 0.0
                return inter_area / union_area

            for fresh_det in detections:
                best_iou = 0.0
                best_idx = -1
                for idx, tracked in enumerate(self._tracked_detections):
                    if tracked["detection"].label == fresh_det.label:
                        iou = calculate_iou(fresh_det.bbox, tracked["detection"].bbox)
                        if iou > best_iou:
                            best_iou = iou
                            best_idx = idx
                
                if best_iou >= 0.25 and best_idx != -1:
                    self._tracked_detections[best_idx]["detection"] = fresh_det
                    self._tracked_detections[best_idx]["last_seen"] = now
                    self._tracked_detections[best_idx]["alpha"] = 1.0
                    matched_tracked_indices.add(best_idx)
                else:
                    new_tracked.append({
                        "detection": fresh_det,
                        "last_seen": now,
                        "alpha": 1.0
                    })

            PERSISTENCE_DURATION = 0.6  # seconds
            active_tracked = []
            
            # Keep matched ones
            for idx in matched_tracked_indices:
                active_tracked.append(self._tracked_detections[idx])
                
            # Decay unmatched ones
            for idx, tracked in enumerate(self._tracked_detections):
                if idx in matched_tracked_indices:
                    continue
                age = now - tracked["last_seen"]
                if age <= PERSISTENCE_DURATION:
                    tracked["alpha"] = max(0.0, 1.0 - (age / PERSISTENCE_DURATION))
                    active_tracked.append(tracked)
                    
            active_tracked.extend(new_tracked)
            self._tracked_detections = active_tracked

            result.detections = detections
            result.scene_description = self.generate_scene_description(detections)
            result.annotated_frame = self._draw_detections(frame.copy(), self._tracked_detections, w, h)
            result.fps = self._update_fps()
            return result

    # ─── Annotation Rendering ─────────────────────────────────────────────────
    def _draw_detections(
        self,
        frame: np.ndarray,
        tracked_items: List[Dict[str, Any]],
        frame_w: int,
        frame_h: int,
    ) -> np.ndarray:
        """Draw futuristic bounding boxes and labels onto the frame with smooth fading."""
        overlay = frame.copy()

        for item in tracked_items:
            det = item["detection"]
            alpha_factor = item.get("alpha", 1.0)
            
            x1, y1, x2, y2 = det.bbox
            base_color = (0, 50, 255) if det.is_obstacle else self._get_class_color(det.label)
            glow_base = (0, 100, 255) if det.is_obstacle else base_color
            
            # Fade calculation
            is_faded = alpha_factor < 0.95
            
            color = tuple(int(c * alpha_factor) for c in base_color)
            glow_color = tuple(int(c * alpha_factor) for c in glow_base)

            # Filled translucent box
            cv2.rectangle(overlay, (x1, y1), (x2, y2), color, -1)
            frame = cv2.addWeighted(overlay, 0.12 * alpha_factor, frame, 1.0 - (0.12 * alpha_factor), 0)
            overlay = frame.copy()

            # Outer glow border
            thicknesses = [(4, 0.3), (2, 0.6), (1, 1.0)]
            if is_faded:
                thicknesses = [(2, 0.4), (1, 0.7)]
                
            for thick, a in thicknesses:
                cv2.rectangle(frame, (x1 - thick, y1 - thick), (x2 + thick, y2 + thick), glow_color, 1)

            # Corner brackets
            bracket_len = min(20, (x2 - x1) // 4, (y2 - y1) // 4)
            bw = 1 if is_faded else 2
            
            corners = [
                ((x1, y1), (x1 + bracket_len, y1), (x1, y1 + bracket_len)),
                ((x2, y1), (x2 - bracket_len, y1), (x2, y1 + bracket_len)),
                ((x1, y2), (x1 + bracket_len, y2), (x1, y2 - bracket_len)),
                ((x2, y2), (x2 - bracket_len, y2), (x2, y2 - bracket_len)),
            ]
            for corner, h_end, v_end in corners:
                cv2.line(frame, corner, h_end, color, bw)
                cv2.line(frame, corner, v_end, color, bw)

            # Label background
            dist_str = f" {det.distance:.1f}m" if det.distance else ""
            label_text = f"{det.label.upper()}{dist_str} {det.confidence:.0%}"
            if is_faded:
                label_text = f"⚙️ {det.label.upper()}{dist_str}"
                
            (lw, lh), _ = cv2.getTextSize(label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.45 if is_faded else 0.5, 1)
            lx, ly = x1, max(y1 - 8, lh + 4)
            cv2.rectangle(frame, (lx, ly - lh - 4), (lx + lw + 8, ly + 2), color, -1)
            
            text_color = (200, 200, 200) if is_faded else (255, 255, 255)
            cv2.putText(frame, label_text, (lx + 4, ly - 2),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45 if is_faded else 0.5, text_color, 1, cv2.LINE_AA)

            # Obstacle warning pulse ring
            if det.is_obstacle and det.distance and det.distance < OBSTACLE_CLOSE_THRESHOLD and not is_faded:
                cx, cy = det.center
                radius = int(min(x2 - x1, y2 - y1) * 0.6)
                pulse = int((time.time() * 4) % 2)
                if pulse == 0:
                    cv2.circle(frame, (cx, cy), radius, (0, 0, 255), 2)

        # FPS overlay
        cv2.putText(
            frame, f"FPS: {self._current_fps:.1f}",
            (frame_w - 100, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.55,
            (0, 255, 136), 1, cv2.LINE_AA,
        )
        return frame

    def draw_tracked_detections(self, frame: np.ndarray) -> np.ndarray:
        """Draw last known persistent detections on a frame (for skipped frames)."""
        with self._lock:
            now = time.time()
            PERSISTENCE_DURATION = 0.6
            active_tracked = []
            
            for tracked in self._tracked_detections:
                age = now - tracked["last_seen"]
                if age <= PERSISTENCE_DURATION:
                    # Keep updating the alpha decay factor
                    tracked["alpha"] = max(0.0, 1.0 - (age / PERSISTENCE_DURATION))
                    active_tracked.append(tracked)
                    
            self._tracked_detections = active_tracked
            return self._draw_detections(frame.copy(), self._tracked_detections, frame.shape[1], frame.shape[0])

    # ─── FPS Tracking ─────────────────────────────────────────────────────────
    def _update_fps(self) -> float:
        self._frame_count += 1
        elapsed = time.time() - self._fps_timer
        if elapsed >= 1.0:
            self._current_fps = self._frame_count / elapsed
            self._frame_count = 0
            self._fps_timer = time.time()
        return self._current_fps

    @property
    def is_loaded(self) -> bool:
        return self._model_loaded

    @property
    def load_error(self) -> Optional[str]:
        return self._load_error
