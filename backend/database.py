import sqlite3

def init_db():
    # create db
    conn = sqlite3.connect("processlens.sqlite")
    conn.execute("PRAGMA foreign_keys = ON")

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

    # commit query
    conn.commit()

    # close connection
    conn.close()

if __name__ == "__main__":
    init_db()