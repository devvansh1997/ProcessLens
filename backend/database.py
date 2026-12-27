import sqlite3

recordings = [
    (23309, "Station 01", "station_01_122026.mp4"),
    (88643, "Station 02", "station_02_28fps.mp4"),
    (37761, "Station 01", "station_01_package_002992.mp4")
]

def get_connection():
    conn = sqlite3.connect("processlens.sqlite")
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn

def seed_recordings(conn: sqlite3.Connection):
    conn.executemany(
        """
        INSERT OR IGNORE INTO recordings (id, station_name, filename) 
        VALUES (?, ?, ?)
        """, recordings
    )

def init_db():
    # call connections function
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS recordings (
        id INTEGER PRIMARY KEY,
        station_name TEXT NOT NULL,
        filename TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
        id INTEGER PRIMARY KEY,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        recording_id INTEGER NOT NULL,
        decision TEXT NOT NULL,
        reviewer TEXT NOT NULL,
        reason TEXT NOT NULL,
        FOREIGN KEY (recording_id) REFERENCES recordings (id) ON DELETE RESTRICT
        )
    """)

    seed_recordings(conn)

    # commit query
    conn.commit()

    # close connection
    conn.close()

if __name__ == "__main__":
    init_db()