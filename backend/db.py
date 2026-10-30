"""SQLite helpers for Sams Logistic AI Tool Hub.

Every AI tool that saves the user time or money must call ``log_savings``
after producing its result. The ROI Dashboard aggregates this table.
"""
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "hub.db")


def get_conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def rows(cur):
    """Convert a sqlite cursor into a list of plain dicts (JSON-friendly)."""
    return [dict(r) for r in cur.fetchall()]


def one(cur):
    r = cur.fetchone()
    return dict(r) if r else None


SAVINGS_SCHEMA = """
CREATE TABLE IF NOT EXISTS savings_log (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    tool          TEXT NOT NULL,
    minutes_saved REAL NOT NULL DEFAULT 0,
    usd_saved     REAL NOT NULL DEFAULT 0,
    note          TEXT DEFAULT '',
    created_at    TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_savings_tool ON savings_log(tool);
CREATE INDEX IF NOT EXISTS idx_savings_date ON savings_log(created_at);
"""


def init_db(conn):
    conn.executescript(SAVINGS_SCHEMA)
    conn.commit()


def log_savings(conn, tool, minutes_saved, usd_saved, note=""):
    """Record the time/money impact of one AI tool run (used by every tool)."""
    conn.execute(
        "INSERT INTO savings_log (tool, minutes_saved, usd_saved, note, created_at) "
        "VALUES (?, ?, ?, ?, datetime('now'))",
        (tool, round(minutes_saved, 1), round(usd_saved, 2), note),
    )
    conn.commit()
