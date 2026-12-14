"""SQLite persistence and legacy-data migration helpers for StudyBuddy AI."""

from __future__ import annotations

import contextlib
import json
import os
import shutil
import sqlite3
from collections.abc import Iterator
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("STUDYBUDDY_DB_PATH") or (BASE_DIR / "app.db"))
UPLOADS_DIR = Path(os.getenv("STUDYBUDDY_UPLOADS_DIR") or (BASE_DIR / "uploads"))
LEGACY_NOTES_DIR = BASE_DIR / "notes"
LEGACY_RESULTS_FILE = BASE_DIR / "results.json"
LEGACY_WRONG_ANSWERS_FILE = BASE_DIR / "wrong_answers.json"
LEGACY_PLANNER_FILE = BASE_DIR / "planner.json"
LEGACY_ACTIVITY_FILE = BASE_DIR / "activity.json"


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


@contextlib.contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """Open, yield within a transaction, and always close a SQLite connection."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Create all application tables if they do not yet exist."""
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                google_sub TEXT UNIQUE NOT NULL,
                email TEXT NOT NULL,
                name TEXT NOT NULL,
                picture TEXT,
                created_at TEXT NOT NULL,
                last_login TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                subject TEXT NOT NULL,
                title TEXT NOT NULL,
                filename TEXT NOT NULL,
                note_type TEXT NOT NULL,
                rel_path TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                UNIQUE(user_id, subject, title),
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS quiz_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                subject TEXT NOT NULL,
                score REAL NOT NULL,
                total REAL NOT NULL,
                percentage REAL NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS wrong_answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                subject TEXT NOT NULL,
                question TEXT NOT NULL,
                correct_answer TEXT NOT NULL,
                explanation TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS planner_plans (
                user_id INTEGER PRIMARY KEY,
                plan_json TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS activity_dates (
                user_id INTEGER NOT NULL,
                activity_date TEXT NOT NULL,
                PRIMARY KEY(user_id, activity_date),
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS app_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )


def _read_legacy_json(path: Path, expected_type: type) -> Any:
    """Safely read a legacy JSON file, returning empty container on missing/invalid data."""
    if not path.is_file():
        return expected_type()
    try:
        raw = path.read_text(encoding="utf-8").strip()
        if not raw:
            return expected_type()
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, expected_type) else expected_type()
    except Exception:
        return expected_type()


def _migrate_legacy_data(conn: sqlite3.Connection, user_id: int) -> None:
    """Assign any pre-existing shared notes and JSON data to the first user once."""
    meta_row = conn.execute(
        "SELECT value FROM app_meta WHERE key = 'legacy_migrated'"
    ).fetchone()
    if meta_row and meta_row["value"] == "1":
        return

    now = utc_now_iso()
    user_upload_root = (UPLOADS_DIR / str(user_id)).resolve()
    user_upload_root.mkdir(parents=True, exist_ok=True)

    # 1. Migrate legacy filesystem notes under notes/<subject>/ to uploads/<user_id>/<subject>/
    if LEGACY_NOTES_DIR.is_dir():
        for subject_dir in sorted(p for p in LEGACY_NOTES_DIR.iterdir() if p.is_dir()):
            subject_name = subject_dir.name
            dest_subject_dir = (user_upload_root / subject_name).resolve()
            if not dest_subject_dir.is_relative_to(user_upload_root):
                continue
            for src_file in sorted(subject_dir.iterdir()):
                if not src_file.is_file() or src_file.suffix.lower() not in (".md", ".txt"):
                    continue
                dest_subject_dir.mkdir(parents=True, exist_ok=True)
                dest_file = (dest_subject_dir / src_file.name).resolve()
                if not dest_file.is_relative_to(dest_subject_dir):
                    continue
                shutil.copy2(src_file, dest_file)
                text_head = ""
                try:
                    text_head = src_file.read_text(encoding="utf-8").lstrip()
                except Exception:
                    text_head = ""
                if src_file.suffix.lower() == ".txt":
                    note_type = "TXT"
                elif text_head.startswith("<!-- source: pdf -->"):
                    note_type = "PDF"
                else:
                    note_type = "MD"
                rel_path = f"{subject_name}/{src_file.name}"
                conn.execute(
                    """
                    INSERT OR IGNORE INTO notes
                        (user_id, subject, title, filename, note_type, rel_path, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (user_id, subject_name, src_file.stem, src_file.name, note_type, rel_path, now, now),
                )

    # 2. Migrate legacy results.json
    for item in _read_legacy_json(LEGACY_RESULTS_FILE, list):
        if not isinstance(item, dict):
            continue
        subj = str(item.get("subject", "")).strip()
        if not subj:
            continue
        try:
            score = float(item.get("score", 0))
            total = float(item.get("total", 1))
            pct = float(item.get("percentage", 0))
        except (TypeError, ValueError):
            continue
        created_at = str(item.get("date") or now)
        conn.execute(
            """
            INSERT INTO quiz_results (user_id, subject, score, total, percentage, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, subj, score, total, pct, created_at),
        )

    # 3. Migrate legacy wrong_answers.json
    for item in _read_legacy_json(LEGACY_WRONG_ANSWERS_FILE, list):
        if not isinstance(item, dict):
            continue
        subj = str(item.get("subject", "")).strip()
        q = str(item.get("question", "")).strip()
        ans = str(item.get("correct_answer", "")).strip()
        if not subj or not q or not ans:
            continue
        exp = str(item.get("explanation", "")).strip()
        created_at = str(item.get("date") or now)
        conn.execute(
            """
            INSERT INTO wrong_answers (user_id, subject, question, correct_answer, explanation, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, subj, q, ans, exp, created_at),
        )

    # 4. Migrate legacy planner.json
    plan_data = _read_legacy_json(LEGACY_PLANNER_FILE, dict)
    if plan_data.get("days"):
        conn.execute(
            """
            INSERT OR IGNORE INTO planner_plans (user_id, plan_json, updated_at)
            VALUES (?, ?, ?)
            """,
            (user_id, json.dumps(plan_data), now),
        )

    # 5. Migrate legacy activity.json
    for d in _read_legacy_json(LEGACY_ACTIVITY_FILE, list):
        clean_d = str(d).strip()
        if clean_d:
            conn.execute(
                """
                INSERT OR IGNORE INTO activity_dates (user_id, activity_date)
                VALUES (?, ?)
                """,
                (user_id, clean_d),
            )

    conn.execute(
        "INSERT OR REPLACE INTO app_meta (key, value) VALUES ('legacy_migrated', '1')"
    )
    conn.execute(
        "INSERT OR REPLACE INTO app_meta (key, value) VALUES ('legacy_migrated_to_user_id', ?)",
        (str(user_id),),
    )


def upsert_google_user(
    google_sub: str,
    email: str,
    name: str,
    picture: str | None = None,
) -> dict[str, Any]:
    """Create or update a Google-authenticated user and migrate legacy data on first login."""
    init_db()
    now = utc_now_iso()
    clean_sub = google_sub.strip()
    clean_email = email.strip()
    clean_name = (name or clean_email.split("@")[0] or "Student").strip()
    clean_picture = (picture or "").strip() or None

    with get_connection() as conn:
        existing = conn.execute(
            "SELECT id FROM users WHERE google_sub = ?",
            (clean_sub,),
        ).fetchone()

        if existing:
            user_id = int(existing["id"])
            conn.execute(
                """
                UPDATE users
                SET email = ?, name = ?, picture = ?, last_login = ?
                WHERE id = ?
                """,
                (clean_email, clean_name, clean_picture, now, user_id),
            )
        else:
            user_count = conn.execute("SELECT COUNT(*) AS cnt FROM users").fetchone()["cnt"]
            cursor = conn.execute(
                """
                INSERT INTO users (google_sub, email, name, picture, created_at, last_login)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (clean_sub, clean_email, clean_name, clean_picture, now, now),
            )
            user_id = int(cursor.lastrowid)
            if int(user_count) == 0:
                _migrate_legacy_data(conn, user_id)

        user_row = conn.execute(
            "SELECT id, google_sub, email, name, picture, created_at, last_login FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
        return dict(user_row)


def get_user_by_id(user_id: int) -> dict[str, Any] | None:
    """Return a user record by internal id, or None if not found."""
    init_db()
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, google_sub, email, name, picture, created_at, last_login FROM users WHERE id = ?",
            (int(user_id),),
        ).fetchone()
        return dict(row) if row else None


def get_user_by_email(email: str) -> dict[str, Any] | None:
    """Return a user record matching an email address (case-insensitive), or None."""
    clean_email = email.strip()
    if not clean_email:
        return None
    init_db()
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, google_sub, email, name, picture, created_at, last_login FROM users WHERE LOWER(email) = LOWER(?)",
            (clean_email,),
        ).fetchone()
        return dict(row) if row else None
