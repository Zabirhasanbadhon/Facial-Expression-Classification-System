"""SQLite persistence for analysis history."""
import os
import json
import sqlite3
import threading
from datetime import datetime

DB_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(DB_DIR, "database.db")


class Database:
    _lock = threading.Lock()

    def __init__(self):
        self.path = DB_PATH
        self._init_schema()

    def _connect(self):
        conn = sqlite3.connect(self.path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self):
        with self._lock, self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS analyses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    video_name TEXT NOT NULL,
                    video_path TEXT NOT NULL,
                    analysis_date TEXT NOT NULL,
                    duration REAL,
                    frames_analyzed INTEGER,
                    total_faces INTEGER,
                    unique_faces INTEGER,
                    most_common TEXT,
                    avg_confidence REAL,
                    distribution_json TEXT,
                    status TEXT DEFAULT 'completed'
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS predictions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    analysis_id INTEGER NOT NULL,
                    frame_number INTEGER,
                    timestamp REAL,
                    face_id INTEGER,
                    expression TEXT,
                    confidence REAL,
                    FOREIGN KEY (analysis_id) REFERENCES analyses(id) ON DELETE CASCADE
                )
            """)
            conn.commit()

    # ---------- Analyses ----------
    def add_analysis(self, video_name, video_path, duration, frames_analyzed,
                     total_faces, unique_faces, most_common, avg_confidence,
                     distribution: dict, status="completed") -> int:
        with self._lock, self._connect() as conn:
            cur = conn.execute("""
                INSERT INTO analyses (video_name, video_path, analysis_date, duration,
                    frames_analyzed, total_faces, unique_faces, most_common,
                    avg_confidence, distribution_json, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (video_name, video_path, datetime.now().isoformat(timespec="seconds"),
                  duration, frames_analyzed, total_faces, unique_faces, most_common,
                  avg_confidence, json.dumps(distribution), status))
            conn.commit()
            return cur.lastrowid

    def add_predictions(self, analysis_id, rows):
        """rows: list of (frame_number, timestamp, face_id, expression, confidence)"""
        with self._lock, self._connect() as conn:
            conn.executemany("""
                INSERT INTO predictions (analysis_id, frame_number, timestamp,
                    face_id, expression, confidence)
                VALUES (?, ?, ?, ?, ?, ?)
            """, [(analysis_id, *r) for r in rows])
            conn.commit()

    def get_analyses(self, limit=None, search=None):
        q = "SELECT * FROM analyses"
        params = []
        if search:
            q += " WHERE video_name LIKE ?"
            params.append(f"%{search}%")
        q += " ORDER BY id DESC"
        if limit:
            q += f" LIMIT {int(limit)}"
        with self._connect() as conn:
            rows = conn.execute(q, params).fetchall()
        return [dict(r) for r in rows]

    def get_analysis(self, analysis_id):
        with self._connect() as conn:
            r = conn.execute("SELECT * FROM analyses WHERE id=?", (analysis_id,)).fetchone()
        if not r:
            return None
        d = dict(r)
        d["distribution"] = json.loads(d.pop("distribution_json") or "{}")
        return d

    def get_predictions(self, analysis_id):
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM predictions WHERE analysis_id=? ORDER BY frame_number",
                (analysis_id,)
            ).fetchall()
        return [dict(r) for r in rows]

    def delete_analysis(self, analysis_id):
        with self._lock, self._connect() as conn:
            conn.execute("DELETE FROM predictions WHERE analysis_id=?", (analysis_id,))
            conn.execute("DELETE FROM analyses WHERE id=?", (analysis_id,))
            conn.commit()

    def delete_all(self):
        with self._lock, self._connect() as conn:
            conn.execute("DELETE FROM predictions")
            conn.execute("DELETE FROM analyses")
            conn.commit()

    # ---------- Stats ----------
    def get_stats(self):
        with self._connect() as conn:
            total = conn.execute("SELECT COUNT(*) c FROM analyses").fetchone()["c"]
            faces = conn.execute("SELECT COALESCE(SUM(total_faces),0) c FROM analyses").fetchone()["c"]
            frames = conn.execute("SELECT COALESCE(SUM(frames_analyzed),0) c FROM analyses").fetchone()["c"]
            rows = conn.execute(
                "SELECT distribution_json FROM analyses WHERE distribution_json IS NOT NULL"
            ).fetchall()
        agg = {}
        for r in rows:
            try:
                d = json.loads(r["distribution_json"])
            except Exception:
                continue
            for k, v in d.items():
                agg[k] = agg.get(k, 0) + v
        most = max(agg.items(), key=lambda x: x[1])[0] if agg else "N/A"
        return {
            "total_sessions": total,
            "total_faces": faces,
            "total_frames": frames,
            "most_common": most,
            "distribution": agg,
        }