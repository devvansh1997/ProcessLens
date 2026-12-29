import os
import sqlite3
from contextlib import closing
from pathlib import Path

MODE = os.environ.get("PROCESSLENS_MODE", "demo")
if MODE not in {"demo", "analysis"}:
    raise ValueError("PROCESSLENS_MODE must be demo or analysis")
DB_PATH = Path(__file__).with_name(
    "processlens.sqlite" if MODE == "demo" else "processlens-analysis.sqlite"
)
RECORDINGS = [
    (23309, "Station 01", "station_01_122026.mp4"),
    (88643, "Station 02", "station_02_28fps.mp4"),
    (37761, "Station 01", "station_01_package_002992.mp4"),
]
FLAGS = [
    (101, 23309, 18, "Possible missing leaflet", "Simulated finding"),
    (102, 23309, 35, "Check package closure", "Simulated finding"),
]


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def claim_recording(recording_id: int) -> bool:
    # Never append generated flags to a recording that already has evidence.
    with closing(get_connection()) as conn, conn:
        cursor = conn.execute("""
            UPDATE recordings SET processing_status = 'processing'
            WHERE id = ? AND processing_status IN ('pending', 'failed')
              AND NOT EXISTS (SELECT 1 FROM flags WHERE recording_id = recordings.id)
        """, (recording_id,))
        return cursor.rowcount == 1


def save_events(recording_id: int, events: list):
    with closing(get_connection()) as conn, conn:
        # Claim completion inside this transaction. If any insert fails,
        # SQLite rolls back both the status and all partial inserts.
        cursor = conn.execute("""
            UPDATE recordings SET processing_status = 'completed'
            WHERE id = ? AND processing_status = 'processing'
        """, (recording_id,))
        if cursor.rowcount != 1:
            raise RuntimeError("Recording is not being processed")

        for event in events:
            conn.execute("""
                INSERT INTO flags (recording_id, timestamp, description, source)
                VALUES (?, ?, ?, ?)
            """, (recording_id, event.peak_timestamp, event.description, "Simulated Inference"))


def mark_failed(recording_id: int):
    with closing(get_connection()) as conn, conn:
        conn.execute("""
            UPDATE recordings SET processing_status = 'failed'
            WHERE id = ? AND processing_status = 'processing'
        """, (recording_id,))


def init_db(seed_flags: bool | None = None):
    if seed_flags is None:
        seed_flags = MODE == "demo"
    with closing(get_connection()) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        columns = {r["name"] for r in conn.execute("PRAGMA table_info(reviews)")}
        if "recording_id" in columns:
            # Old reviews cannot safely be attributed to a specific flag.
            if conn.execute("SELECT 1 FROM reviews LIMIT 1").fetchone():
                raise RuntimeError("Map existing recording reviews to flags before migrating.")
            conn.execute("DROP TABLE reviews")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS recordings (
                id INTEGER PRIMARY KEY,
                station_name TEXT NOT NULL,
                filename TEXT NOT NULL
            )
        """)
        # Upgrade the original demo in place, preserving IDs and review links.
        columns = {r["name"] for r in conn.execute("PRAGMA table_info(recordings)")}
        if "processing_status" not in columns:
            conn.execute("""
                ALTER TABLE recordings ADD COLUMN processing_status TEXT NOT NULL
                DEFAULT 'pending'
                CHECK (processing_status IN ('pending', 'processing', 'completed', 'failed'))
            """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS flags (
                id INTEGER PRIMARY KEY,
                recording_id INTEGER NOT NULL REFERENCES recordings(id) ON DELETE RESTRICT,
                timestamp REAL NOT NULL CHECK (timestamp >= 0),
                description TEXT NOT NULL,
                source TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY,
                flag_id INTEGER NOT NULL UNIQUE REFERENCES flags(id) ON DELETE RESTRICT,
                decision TEXT NOT NULL CHECK (decision IN ('confirmed', 'dismissed', 'uncertain')),
                reason TEXT NOT NULL,
                reviewer TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.executemany("""
            INSERT INTO recordings (id, station_name, filename) VALUES (?, ?, ?)
            ON CONFLICT(id) DO NOTHING
        """, RECORDINGS)
        if seed_flags and not conn.execute("SELECT 1 FROM flags LIMIT 1").fetchone():
            conn.executemany("""
                INSERT INTO flags (id, recording_id, timestamp, description, source)
                VALUES (?, ?, ?, ?, ?) ON CONFLICT(id) DO NOTHING
            """, FLAGS)


def get_recordings(recording_id: int | None = None) -> list[dict]:
    query = """
        SELECT r.*, f.id AS flag_id, f.timestamp, f.description, f.source,
               v.id AS review_id, v.decision, v.reason, v.reviewer, v.created_at
        FROM recordings r
        LEFT JOIN flags f ON f.recording_id = r.id
        LEFT JOIN reviews v ON v.flag_id = f.id
        WHERE ? IS NULL OR r.id = ?
        ORDER BY r.id, f.timestamp, f.id
    """
    recordings = {}
    with closing(get_connection()) as conn:
        for row in conn.execute(query, (recording_id, recording_id)):
            recording = recordings.setdefault(row["id"], {
                "id": row["id"], "station_name": row["station_name"],
                "filename": row["filename"], "flags": [],
                "processing_status": row["processing_status"],
            })
            if row["flag_id"] is None:
                continue
            review = None
            if row["review_id"] is not None:
                review = {key: row[key] for key in ("decision", "reason", "reviewer", "created_at")}
            recording["flags"].append({
                "id": row["flag_id"], "timestamp": row["timestamp"],
                "description": row["description"], "source": row["source"],
                "review": review,
            })
    return list(recordings.values())


def insert_review(flag_id: int, decision: str, reason: str, reviewer: str):
    with closing(get_connection()) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        if not conn.execute("SELECT 1 FROM flags WHERE id = ?", (flag_id,)).fetchone():
            return None
        result = conn.execute("""
            INSERT INTO reviews (flag_id, decision, reason, reviewer)
            VALUES (?, ?, ?, ?) ON CONFLICT(flag_id) DO NOTHING
            RETURNING *
        """, (flag_id, decision, reason, reviewer)).fetchone()
        if result is None:
            raise AlreadyReviewed
        return dict(result)


class AlreadyReviewed(Exception):
    pass


if __name__ == "__main__":
    init_db()
