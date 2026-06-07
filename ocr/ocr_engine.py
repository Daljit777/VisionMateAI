"""
VisionMate AI - OCR Pipeline
==============================
Tesseract-based text extraction from camera frames
with preprocessing for improved accuracy.
"""

import logging
import threading
from typing import Optional, Tuple

import cv2
import numpy as np

from config.settings import TESSERACT_PATH, OCR_LANGUAGES, OCR_PREPROCESS_SCALE

logger = logging.getLogger(__name__)


class OCREngine:
    """
    Tesseract OCR pipeline with image preprocessing:
    - Grayscale conversion
    - Adaptive thresholding / OTSU binarization
    - Upscaling for small text
    - Noise removal and deskewing
    """

    def __init__(self):
        self._available = False
        self._lock = threading.Lock()
        self._init_tesseract()

    def _init_tesseract(self):
        try:
            import pytesseract
            pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH
            # Quick test
            test_img = np.ones((50, 200, 3), dtype=np.uint8) * 255
            pytesseract.image_to_string(test_img)
            self._pytesseract = pytesseract
            self._available = True
            logger.info("Tesseract OCR initialized successfully")
        except Exception as e:
            logger.warning(f"Tesseract not available: {e}")
            self._pytesseract = None
            self._available = False

    # ─── Preprocessing ────────────────────────────────────────────────────────
    def _preprocess(self, frame: np.ndarray) -> np.ndarray:
        """Apply a sequence of image processing steps to improve OCR accuracy."""
        # Upscale
        h, w = frame.shape[:2]
        scale = OCR_PREPROCESS_SCALE
        upscaled = cv2.resize(frame, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_CUBIC)

        # Grayscale
        gray = cv2.cvtColor(upscaled, cv2.COLOR_BGR2GRAY)

        # Denoise
        denoised = cv2.fastNlMeansDenoising(gray, h=10)

        # Adaptive threshold
        thresh = cv2.adaptiveThreshold(
            denoised, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2,
        )

        # Morphological closing to connect broken characters
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
        processed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        return processed

    def _preprocess_dark_bg(self, frame: np.ndarray) -> np.ndarray:
        """Alternative pipeline for dark backgrounds (e.g., LCD screens)."""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)
        return thresh

    # ─── Text Extraction ──────────────────────────────────────────────────────
    def extract_text(self, frame: np.ndarray, lang: str = "eng") -> Tuple[str, float]:
        """
        Extract text from a BGR frame.
        Returns (extracted_text, confidence_0_to_100).
        """
        if not self._available or self._pytesseract is None:
            return ("Tesseract OCR not available. Please install Tesseract.", 0.0)

        with self._lock:
            try:
                processed = self._preprocess(frame)
                # Custom config for document-like content
                config = r"--oem 3 --psm 6"
                data = self._pytesseract.image_to_data(
                    processed,
                    lang=lang,
                    config=config,
                    output_type=self._pytesseract.Output.DICT,
                )
                words, confs = [], []
                for i, word in enumerate(data["text"]):
                    c = int(data["conf"][i])
                    if c > 40 and word.strip():
                        words.append(word.strip())
                        confs.append(c)

                text = " ".join(words).strip()
                avg_conf = sum(confs) / len(confs) if confs else 0.0

                # If no results, try dark-bg pipeline
                if not text:
                    processed2 = self._preprocess_dark_bg(frame)
                    text = self._pytesseract.image_to_string(
                        processed2, lang=lang, config=config
                    ).strip()
                    avg_conf = 50.0 if text else 0.0

                return (text, avg_conf)
            except Exception as e:
                logger.error(f"OCR error: {e}")
                return ("", 0.0)

    def extract_text_regions(self, frame: np.ndarray) -> list:
        """
        Detect text regions and return bounding boxes with text.
        Returns list of {'text': str, 'bbox': (x, y, w, h), 'conf': float}
        """
        if not self._available or self._pytesseract is None:
            return []

        with self._lock:
            try:
                processed = self._preprocess(frame)
                data = self._pytesseract.image_to_data(
                    processed,
                    config="--oem 3 --psm 11",
                    output_type=self._pytesseract.Output.DICT,
                )
                regions = []
                for i, word in enumerate(data["text"]):
                    c = int(data["conf"][i])
                    if c > 50 and word.strip():
                        scale = 1.0 / OCR_PREPROCESS_SCALE
                        x = int(data["left"][i] * scale)
                        y = int(data["top"][i] * scale)
                        w = int(data["width"][i] * scale)
                        h = int(data["height"][i] * scale)
                        regions.append({
                            "text": word.strip(),
                            "bbox": (x, y, w, h),
                            "conf": c / 100.0,
                        })
                return regions
            except Exception as e:
                logger.error(f"OCR region error: {e}")
                return []

    def annotate_frame(self, frame: np.ndarray, regions: list) -> np.ndarray:
        """Draw OCR text boxes on the frame."""
        annotated = frame.copy()
        for region in regions:
            x, y, w, h = region["bbox"]
            text = region["text"]
            cv2.rectangle(annotated, (x, y), (x + w, y + h), (0, 255, 200), 1)
            cv2.putText(annotated, text, (x, y - 3),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 200), 1, cv2.LINE_AA)
        return annotated

    @property
    def is_available(self) -> bool:
        return self._available
