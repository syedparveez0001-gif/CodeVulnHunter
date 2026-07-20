import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "patterns.db")

DEFAULT = [
    (r"\beval\(|\bexec\(", "insecure-eval", 9.0),
    (r"os\.system\(|subprocess\.Popen\(|subprocess\.call\(|subprocess\.run\(", "command-injection", 9.5),
    (r"\.execute\(|\.executemany\(|cursor\.execute\(", "sql-injection-like", 8.0),
]


def seed():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    cur = conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS patterns (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pattern TEXT NOT NULL,
        tag TEXT NOT NULL,
        severity REAL NOT NULL
    )""")
    cur.execute("DELETE FROM patterns")
    cur.executemany("INSERT INTO patterns (pattern, tag, severity) VALUES (?, ?, ?)", DEFAULT)
    conn.commit()
    conn.close()
    print("Seeded", DB_PATH)


if __name__ == "__main__":
    seed()
