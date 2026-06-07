"""
VisionMate AI - Database Manager
==================================
SQLite-based persistence layer for detection history, settings, and logs.
"""

import sqlite3
import json
import threading
from datetime import datetime
from typing import Optional, List, Dict, Any

from config.settings import DATABASE_PATH, MAX_HISTORY_RECORDS


class DatabaseManager:
    """
    Thread-safe SQLite database manager.
    Stores detection history, OCR results, and application settings.
    """

    _instance: Optional["DatabaseManager"] = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if hasattr(self, "_initialized"):
            return
        self._initialized = True
        self._local = threading.local()
        self._db_path = DATABASE_PATH
        self._init_db()

    # ─── Connection ────────────────────────────────────────────────────────────
    def _get_conn(self) -> sqlite3.Connection:
        """Return a per-thread SQLite connection."""
        if not hasattr(self._local, "conn") or self._local.conn is None:
            self._local.conn = sqlite3.connect(self._db_path, check_same_thread=False)
            self._local.conn.row_factory = sqlite3.Row
            self._local.conn.execute("PRAGMA journal_mode=WAL")
            self._local.conn.execute("PRAGMA synchronous=NORMAL")
        return self._local.conn

    # ─── Schema Initialization ─────────────────────────────────────────────────
    def _init_db(self):
        """Create tables if they don't exist."""
        conn = self._get_conn()
        cursor = conn.cursor()

        cursor.executescript("""
            CREATE TABLE IF NOT EXISTS detection_history (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp   TEXT    NOT NULL,
                mode        TEXT    NOT NULL DEFAULT 'detection',
                objects     TEXT    NOT NULL,  -- JSON list of detected objects
                scene_desc  TEXT,
                confidence  REAL,
                distance    REAL,
                image_path  TEXT
            );

            CREATE TABLE IF NOT EXISTS ocr_history (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp   TEXT    NOT NULL,
                raw_text    TEXT    NOT NULL,
                language    TEXT    NOT NULL DEFAULT 'en',
                image_path  TEXT
            );

            CREATE TABLE IF NOT EXISTS voice_commands (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp   TEXT    NOT NULL,
                command     TEXT    NOT NULL,
                result      TEXT
            );

            CREATE TABLE IF NOT EXISTS app_settings (
                key         TEXT    PRIMARY KEY,
                value       TEXT    NOT NULL,
                updated_at  TEXT    NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_detection_ts  ON detection_history(timestamp);
            CREATE INDEX IF NOT EXISTS idx_ocr_ts        ON ocr_history(timestamp);
        """)
        conn.commit()

    # ─── Detection History ────────────────────────────────────────────────────
    def save_detection(
        self,
        objects: List[str],
        mode: str = "detection",
        scene_desc: str = "",
        confidence: float = 0.0,
        distance: float = 0.0,
        image_path: str = "",
    ) -> int:
        """Persist a detection event and return its row ID."""
        conn = self._get_conn()
        cursor = conn.cursor()
        ts = datetime.now().isoformat()
        cursor.execute(
            """INSERT INTO detection_history
               (timestamp, mode, objects, scene_desc, confidence, distance, image_path)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (ts, mode, json.dumps(objects), scene_desc, confidence, distance, image_path),
        )
        conn.commit()
        # Trim oldest records beyond limit
        cursor.execute(
            """DELETE FROM detection_history WHERE id NOT IN
               (SELECT id FROM detection_history ORDER BY id DESC LIMIT ?)""",
            (MAX_HISTORY_RECORDS,),
        )
        conn.commit()
        return cursor.lastrowid

    def get_detection_history(
        self,
        limit: int = 100,
        mode: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Retrieve detection history with optional filters."""
        conn = self._get_conn()
        query = "SELECT * FROM detection_history"
        conditions, params = [], []

        if mode:
            conditions.append("mode = ?")
            params.append(mode)
        if start_date:
            conditions.append("timestamp >= ?")
            params.append(start_date)
        if end_date:
            conditions.append("timestamp <= ?")
            params.append(end_date)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += f" ORDER BY timestamp DESC LIMIT {limit}"

        cursor = conn.execute(query, params)
        rows = cursor.fetchall()
        result = []
        for row in rows:
            d = dict(row)
            try:
                d["objects"] = json.loads(d["objects"])
            except Exception:
                d["objects"] = []
            result.append(d)
        return result

    def get_detection_stats(self) -> Dict[str, Any]:
        """Aggregate statistics for the stats dashboard."""
        conn = self._get_conn()
        total = conn.execute("SELECT COUNT(*) FROM detection_history").fetchone()[0]
        today = datetime.now().strftime("%Y-%m-%d")
        today_count = conn.execute(
            "SELECT COUNT(*) FROM detection_history WHERE timestamp LIKE ?",
            (f"{today}%",),
        ).fetchone()[0]
        ocr_count = conn.execute("SELECT COUNT(*) FROM ocr_history").fetchone()[0]
        cmd_count = conn.execute("SELECT COUNT(*) FROM voice_commands").fetchone()[0]
        return {
            "total_detections": total,
            "today_detections": today_count,
            "ocr_scans": ocr_count,
            "voice_commands": cmd_count,
        }

    # ─── OCR History ─────────────────────────────────────────────────────────
    def save_ocr(self, raw_text: str, language: str = "en", image_path: str = "") -> int:
        conn = self._get_conn()
        ts = datetime.now().isoformat()
        cursor = conn.execute(
            "INSERT INTO ocr_history (timestamp, raw_text, language, image_path) VALUES (?, ?, ?, ?)",
            (ts, raw_text, language, image_path),
        )
        conn.commit()
        return cursor.lastrowid

    def get_ocr_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        conn = self._get_conn()
        cursor = conn.execute(
            "SELECT * FROM ocr_history ORDER BY timestamp DESC LIMIT ?", (limit,)
        )
        return [dict(row) for row in cursor.fetchall()]

    # ─── Voice Commands ───────────────────────────────────────────────────────
    def save_voice_command(self, command: str, result: str = "") -> int:
        conn = self._get_conn()
        ts = datetime.now().isoformat()
        cursor = conn.execute(
            "INSERT INTO voice_commands (timestamp, command, result) VALUES (?, ?, ?)",
            (ts, command, result),
        )
        conn.commit()
        return cursor.lastrowid

    # ─── App Settings ─────────────────────────────────────────────────────────
    def get_setting(self, key: str, default: Any = None) -> Any:
        conn = self._get_conn()
        row = conn.execute(
            "SELECT value FROM app_settings WHERE key = ?", (key,)
        ).fetchone()
        if row is None:
            return default
        try:
            return json.loads(row["value"])
        except Exception:
            return row["value"]

    def set_setting(self, key: str, value: Any):
        conn = self._get_conn()
        ts = datetime.now().isoformat()
        conn.execute(
            """INSERT INTO app_settings (key, value, updated_at)
               VALUES (?, ?, ?)
               ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at""",
            (key, json.dumps(value), ts),
        )
        conn.commit()

    def close(self):
        if hasattr(self._local, "conn") and self._local.conn:
            self._local.conn.close()
            self._local.conn = None


# Singleton accessor
db = DatabaseManager()
