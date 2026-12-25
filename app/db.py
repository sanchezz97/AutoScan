import json
import sqlite3
from contextlib import contextmanager

from app import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS cases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    make TEXT NOT NULL,
    model TEXT NOT NULL,
    year INTEGER NOT NULL,
    assessment TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_id INTEGER NOT NULL REFERENCES cases(id),
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS images (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_id INTEGER NOT NULL REFERENCES cases(id),
    message_id INTEGER NOT NULL REFERENCES messages(id),
    filename TEXT NOT NULL
);
"""


@contextmanager
def connect():
    conn = sqlite3.connect(config.DATA_DIR / "preperito.db")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_db():
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    with connect() as conn:
        conn.executescript(SCHEMA)


def _to_case(row):
    case = dict(row)
    case["assessment"] = json.loads(case["assessment"])
    return case


def create_case(make, model, year):
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO cases (make, model, year) VALUES (?, ?, ?)",
            (make, model, year),
        )
    return get_case(cursor.lastrowid)


def list_cases():
    with connect() as conn:
        rows = conn.execute("SELECT * FROM cases ORDER BY id DESC").fetchall()
    return [_to_case(row) for row in rows]


def get_case(case_id):
    with connect() as conn:
        row = conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
    return _to_case(row) if row else None


def get_messages(case_id):
    with connect() as conn:
        messages = [
            dict(row) | {"images": []}
            for row in conn.execute(
                "SELECT id, role, content, created_at FROM messages WHERE case_id = ? ORDER BY id",
                (case_id,),
            )
        ]
        by_id = {message["id"]: message for message in messages}
        for row in conn.execute(
            "SELECT message_id, filename FROM images WHERE case_id = ? ORDER BY id",
            (case_id,),
        ):
            by_id[row["message_id"]]["images"].append(row["filename"])
    return messages


def image_belongs_to_case(case_id, filename):
    with connect() as conn:
        row = conn.execute(
            "SELECT 1 FROM images WHERE case_id = ? AND filename = ?",
            (case_id, filename),
        ).fetchone()
    return row is not None


def save_turn(case_id, text, filenames, answer, assessment):
    """Guarda el turno completo en una sola transacción."""
    with connect() as conn:
        message_id = conn.execute(
            "INSERT INTO messages (case_id, role, content) VALUES (?, 'user', ?)",
            (case_id, text),
        ).lastrowid
        conn.executemany(
            "INSERT INTO images (case_id, message_id, filename) VALUES (?, ?, ?)",
            [(case_id, message_id, filename) for filename in filenames],
        )
        conn.execute(
            "INSERT INTO messages (case_id, role, content) VALUES (?, 'assistant', ?)",
            (case_id, answer),
        )
        conn.execute(
            "UPDATE cases SET assessment = ? WHERE id = ?",
            (json.dumps(assessment, ensure_ascii=False), case_id),
        )
