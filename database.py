import sqlite3

DB_NAME = "candidates.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            phone TEXT,
            experience INTEGER,
            education TEXT,
            skills TEXT,
            resume_file TEXT,
            is_deleted INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()
