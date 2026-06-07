"""
VisionMate AI - Voice Engine (Bulletproof v2)
===============================================
- Fresh pyttsx3 engine per utterance (avoids SAPI5 hang)
- Queue capped at 2 items max (always speaks the LATEST detection)
- Clears stale items automatically
"""

import threading
import queue
import time
import logging
from typing import Optional, Callable

from config.settings import TTS_RATE, TTS_VOLUME, ANNOUNCEMENT_COOLDOWN

logger = logging.getLogger(__name__)

# Maximum items in the speech queue — keeps voice in sync with reality
MAX_QUEUE_SIZE = 2


class TTSEngine:
    """
    Bulletproof TTS: fresh pyttsx3 engine per utterance.
    Queue is capped — old stale items are dropped so voice
    always describes what's happening RIGHT NOW.
    """

    def __init__(self):
        self._queue: queue.Queue = queue.Queue()
        self._stop_event = threading.Event()
        self._speaking = False

        self._thread = threading.Thread(
            target=self._worker, daemon=True, name="TTS"
        )
        self._thread.start()

    def _create_engine(self):
        """Create a FRESH pyttsx3 engine instance."""
        import pyttsx3
        try:
            engine = pyttsx3.init()
            engine.setProperty("rate", TTS_RATE)
            engine.setProperty("volume", TTS_VOLUME)
            voices = engine.getProperty("voices")
            for v in voices:
                name_lower = v.name.lower()
                if "zira" in name_lower or "hazel" in name_lower:
                    engine.setProperty("voice", v.id)
                    break
            return engine
        except Exception as e:
            logger.error(f"Failed to create TTS engine: {e}")
            return None

    def _worker(self):
        logger.info("TTS worker thread started")
        while not self._stop_event.is_set():
            try:
                text = self._queue.get(timeout=0.3)
                if text is None:
                    break

                self._speaking = True
                logger.info(f"🔊 Speaking: '{text}'")

                engine = self._create_engine()
                if engine:
                    try:
                        engine.say(text)
                        engine.runAndWait()
                        engine.stop()
                    except Exception as e:
                        logger.error(f"TTS speak error: {e}")
                    finally:
                        try:
                            del engine
                        except Exception:
                            pass

                self._speaking = False
                self._queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"TTS worker error: {e}")
                self._speaking = False

    def speak(self, text: str, priority: bool = False):
        """
        Queue text for speech.
        - If queue is full, drops OLDEST item to make room
        - If priority, clears entire queue first
        """
        if not text:
            return

        if priority:
            self._clear_queue()

        # If queue already at max, drop the oldest to stay current
        while self._queue.qsize() >= MAX_QUEUE_SIZE:
            try:
                dropped = self._queue.get_nowait()
                self._queue.task_done()
                logger.debug(f"Dropped stale: '{dropped}'")
            except queue.Empty:
                break

        self._queue.put(text)
        logger.info(f"📝 Queued: '{text}' (queue: {self._queue.qsize()})")

    def _clear_queue(self):
        while not self._queue.empty():
            try:
                self._queue.get_nowait()
                self._queue.task_done()
            except queue.Empty:
                break

    def stop(self):
        self._clear_queue()

    @property
    def is_speaking(self) -> bool:
        return self._speaking

    def shutdown(self):
        self._stop_event.set()
        self._queue.put(None)


class VoiceAssistant:
    """
    High-level voice assistant with per-label cooldown.
    Only announces objects with high confidence from the detector.
    """

    def __init__(self, command_callback: Optional[Callable] = None):
        self._command_callback = command_callback
        self.tts = TTSEngine()
        self._announced: dict = {}  # label → last announce time
        self._cooldown = ANNOUNCEMENT_COOLDOWN

    def announce_object(self, label: str, confidence: float,
                        distance: Optional[float] = None,
                        position: str = "ahead") -> bool:
        """
        Announce a detected object only if:
        1. Cooldown for this label has expired
        2. Confidence is high enough
        Returns True if actually spoken.
        """
        # Extra safety: skip anything below 50% confidence
        if confidence < 0.50:
            return False

        now = time.time()
        last = self._announced.get(label, 0)
        if now - last < self._cooldown:
            return False

        self._announced[label] = now

        # Build clear, short announcement
        if distance and distance < 1.5:
            msg = f"{label}, very close, {position}"
        elif distance:
            msg = f"{label}, {distance:.1f} meters, {position}"
        else:
            msg = f"{label}, {position}"

        logger.info(f"🎯 Announcing: {msg} (conf: {confidence:.0%})")
        self.tts.speak(msg)
        return True

    def announce_obstacle(self, label: str, distance: Optional[float] = None):
        """Urgent obstacle warning — clears queue first."""
        if distance and distance < 1.0:
            msg = f"Warning! {label} very close!"
        elif distance and distance < 2.0:
            msg = f"Caution, {label}, {distance:.1f} meters ahead"
        else:
            msg = f"Obstacle, {label}, ahead"

        logger.info(f"⚠️ Obstacle: {msg}")
        self.tts.speak(msg, priority=True)

    def announce_scene(self, description: str):
        self.tts.speak(description)

    def speak(self, text: str, priority: bool = False):
        self.tts.speak(text, priority=priority)

    def stop_speaking(self):
        self.tts.stop()

    def greet(self):
        self.tts.speak("VisionMate AI ready. Detection active.")

    def shutdown(self):
        self.tts.shutdown()
