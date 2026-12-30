import sqlite3
from contextlib import contextmanager

from utils.config import ROOT

DB_PATH = ROOT / "data" / "documind.db"
SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY, email TEXT UNIQUE NOT NULL, salt BLOB NOT NULL,
    password_hash BLOB NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS documents(
    id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name TEXT NOT NULL, file TEXT NOT NULL, sha256 TEXT NOT NULL, size INTEGER NOT NULL,
    pages INTEGER NOT NULL, status TEXT NOT NULL, error TEXT NOT NULL,
    created_at TEXT DEFAULT (datetime('now','localtime')), UNIQUE(user_id, sha256));
CREATE TABLE IF NOT EXISTS pages(
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    page_number INTEGER NOT NULL, text TEXT NOT NULL, PRIMARY KEY(document_id, page_number));
CREATE TABLE IF NOT EXISTS chunks(
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    position INTEGER NOT NULL, page_number INTEGER NOT NULL, text TEXT NOT NULL,
    PRIMARY KEY(document_id, position));
CREATE TABLE IF NOT EXISTS indexed(
    document_id INTEGER PRIMARY KEY REFERENCES documents(id) ON DELETE CASCADE, model TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS messages(
    id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role TEXT NOT NULL, content TEXT NOT NULL, sources TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS summaries(
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    kind TEXT NOT NULL, content TEXT NOT NULL, PRIMARY KEY(document_id, kind));
CREATE TABLE IF NOT EXISTS activity(
    id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    event TEXT NOT NULL, name TEXT NOT NULL, created_at TEXT DEFAULT (datetime('now','localtime')));
"""


@contextmanager
def connect():
    DB_PATH.parent.mkdir(exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    try:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript(SCHEMA)
        yield db
        db.commit()
    finally:
        db.close()
