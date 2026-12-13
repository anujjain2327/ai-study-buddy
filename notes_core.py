# Standard library imports for files, JSON, math checks, regex, and timestamps.
import io
import json
import math
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

# Import PdfReader from pypdf to pull text out of uploaded PDF files.
from pypdf import PdfReader

import db

# Always resolve paths relative to this file so both MCP and Flask find the same folders.
BASE_DIR = Path(__file__).resolve().parent
NOTES_DIR = BASE_DIR / "notes"
NOTES_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_FILE = BASE_DIR / "results.json"
WRONG_ANSWERS_FILE = BASE_DIR / "wrong_answers.json"
PLANNER_FILE = BASE_DIR / "planner.json"
ACTIVITY_FILE = BASE_DIR / "activity.json"

# Supported extensions saved inside notes/<subject>/.
NOTE_EXTENSIONS = (".md", ".txt")
# Supported file types accepted by the web uploader.
UPLOAD_EXTENSIONS = {".txt", ".md", ".pdf"}
# Marker placed at the top of PDF-converted .md notes so the UI knows they came from a PDF.
PDF_SOURCE_MARKER = "<!-- source: pdf -->"

# Reserved file names on Windows that cannot be used safely as folder or file names.
_WINDOWS_RESERVED = {
    "CON", "PRN", "AUX", "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


class StudyBuddyError(Exception):
    """Custom error shared by both the MCP server and the Flask web app."""

    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def sanitize_name(value: str, label: str, strip_ext: bool = False) -> str:
    """Clean a subject or note title so it is safe to use in a file path."""
    cleaned = value.strip()

    # Remove common note extensions if the caller included one in the title.
    if strip_ext:
        lower = cleaned.lower()
        for ext in (".md", ".txt", ".pdf"):
            if lower.endswith(ext):
                cleaned = cleaned[: -len(ext)].strip()
                break

    if not cleaned:
        raise StudyBuddyError(f"{label} cannot be empty.", status_code=400)

    # Replace spaces and unsafe characters (like /, \, :, ..) with underscores.
    safe = re.sub(r"[^A-Za-z0-9_-]+", "_", cleaned).strip("_")

    if not safe:
        raise StudyBuddyError(
            f"{label} must contain at least one letter or number.", status_code=400
        )

    if safe.upper() in _WINDOWS_RESERVED:
        raise StudyBuddyError(
            f"{label} '{safe}' is a reserved system name. Please choose another.",
            status_code=400,
        )

    return safe


def _get_notes_root(user_id: int | None = None) -> Path:
    """Return the root directory for notes (per-user uploads/<user_id>/ or shared notes/)."""
    if user_id is None:
        return NOTES_DIR
    user_dir = (db.UPLOADS_DIR / str(int(user_id))).resolve()
    if not user_dir.is_relative_to(db.UPLOADS_DIR.resolve()):
        raise StudyBuddyError("Invalid user storage path.", status_code=400)
    user_dir.mkdir(parents=True, exist_ok=True)
    return user_dir


def get_subject_dir(subject: str, user_id: int | None = None) -> Path:
    """Return the safe folder path for a subject inside notes/ or uploads/<user_id>/."""
    safe_subject = sanitize_name(subject, "Subject")
    notes_root = _get_notes_root(user_id).resolve()
    subject_dir = (notes_root / safe_subject).resolve()

    if not subject_dir.is_relative_to(notes_root):
        raise StudyBuddyError("Invalid subject path.", status_code=400)

    return subject_dir


def get_note_path(
    subject: str, title: str, extension: str = ".md", user_id: int | None = None
) -> Path:
    """Return the safe file path for a note inside the user's subject folder."""
    subject_dir = get_subject_dir(subject, user_id=user_id)
    safe_title = sanitize_name(title, "Title", strip_ext=True)
    note_path = (subject_dir / f"{safe_title}{extension}").resolve()

    if not note_path.is_relative_to(subject_dir):
        raise StudyBuddyError("Invalid note path.", status_code=400)

    return note_path


def _resolve_user_note_file(user_id: int, rel_path: str) -> Path:
    """Verify a stored rel_path resolves strictly within uploads/<user_id>/."""
    user_root = _get_notes_root(user_id).resolve()
    candidate = (user_root / rel_path).resolve()
    if not candidate.is_relative_to(user_root):
        raise StudyBuddyError("Access denied for note path.", status_code=403)
    return candidate


def find_existing_note_path(
    subject: str, title: str, user_id: int | None = None
) -> Path:
    """Find an existing .md or .txt note matching the given subject and title."""
    safe_subject = sanitize_name(subject, "Subject")
    safe_title = sanitize_name(title, "Title", strip_ext=True)

    if user_id is not None:
        db.init_db()
        with db.get_connection() as conn:
            row = conn.execute(
                """
                SELECT rel_path FROM notes
                WHERE user_id = ? AND subject = ? AND title = ?
                """,
                (int(user_id), safe_subject, safe_title),
            ).fetchone()
        if row:
            candidate = _resolve_user_note_file(int(user_id), str(row["rel_path"]))
            if candidate.is_file():
                return candidate
        raise StudyBuddyError(
            f"Note '{safe_title}' was not found in subject '{safe_subject}'.",
            status_code=404,
        )

    subject_dir = get_subject_dir(subject)

    # Check if the caller explicitly asked for .txt or .md first.
    lower_title = title.strip().lower()
    if lower_title.endswith(".txt"):
        preferred = (subject_dir / f"{safe_title}.txt").resolve()
        if preferred.is_file() and preferred.is_relative_to(subject_dir):
            return preferred

    # Otherwise check .md first, then .txt.
    for ext in NOTE_EXTENSIONS:
        candidate = (subject_dir / f"{safe_title}{ext}").resolve()
        if candidate.is_file() and candidate.is_relative_to(subject_dir):
            return candidate

    raise StudyBuddyError(
        f"Note '{safe_title}' was not found in subject '{subject_dir.name}'.",
        status_code=404,
    )


def _detect_note_type(note_path: Path, content: str | None = None) -> str:
    """Determine whether a saved note should be labeled PDF, TXT, or MD."""
    if note_path.suffix.lower() == ".txt":
        return "TXT"

    text = content if content is not None else note_path.read_text(encoding="utf-8")
    if text.lstrip().startswith(PDF_SOURCE_MARKER):
        return "PDF"

    return "MD"


def _strip_pdf_marker(text: str) -> str:
    """Remove the hidden PDF source comment when showing text or building snippets."""
    stripped = text.lstrip()
    if stripped.startswith(PDF_SOURCE_MARKER):
        return stripped[len(PDF_SOURCE_MARKER) :].lstrip("\r\n")
    return text


def _iter_subject_notes(subject_dir: Path) -> list[Path]:
    """Return all .md and .txt note files inside a subject folder, sorted by title."""
    files = [
        file
        for file in subject_dir.iterdir()
        if file.is_file() and file.suffix.lower() in NOTE_EXTENSIONS
    ]
    return sorted(files, key=lambda p: p.name.lower())


def _make_snippet(text: str, keyword: str, radius: int = 50) -> str:
    """Create a short one-line preview showing where the keyword appears in a note."""
    collapsed = " ".join(_strip_pdf_marker(text).split())
    if not collapsed:
        return ""

    index = collapsed.lower().find(keyword.lower())
    if index == -1:
        return collapsed[: radius * 2] + ("..." if len(collapsed) > radius * 2 else "")

    start = max(0, index - radius)
    end = min(len(collapsed), index + len(keyword) + radius)
    prefix = "..." if start > 0 else ""
    suffix = "..." if end < len(collapsed) else ""
    return f"{prefix}{collapsed[start:end]}{suffix}"


def _upsert_user_note_record(
    user_id: int, subject: str, title: str, filename: str, note_type: str, rel_path: str
) -> bool:
    """Insert or update a note metadata row for a user, returning True if it previously existed."""
    db.init_db()
    now = db.utc_now_iso()
    with db.get_connection() as conn:
        existing = conn.execute(
            """
            SELECT id, rel_path FROM notes
            WHERE user_id = ? AND subject = ? AND title = ?
            """,
            (int(user_id), subject, title),
        ).fetchone()
        if existing:
            old_rel = str(existing["rel_path"])
            if old_rel != rel_path:
                old_file = _resolve_user_note_file(int(user_id), old_rel)
                if old_file.is_file():
                    old_file.unlink()
            conn.execute(
                """
                UPDATE notes
                SET filename = ?, note_type = ?, rel_path = ?, updated_at = ?
                WHERE id = ? AND user_id = ?
                """,
                (filename, note_type, rel_path, now, int(existing["id"]), int(user_id)),
            )
            return True

        conn.execute(
            """
            INSERT INTO notes (user_id, subject, title, filename, note_type, rel_path, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (int(user_id), subject, title, filename, note_type, rel_path, now, now),
        )
        return False


def add_note(subject: str, title: str, content: str, user_id: int | None = None) -> str:
    """Save a Markdown note under uploads/<user_id>/<subject>/<title>.md (or notes/ if user_id is None)."""
    note_path = get_note_path(subject, title, extension=".md", user_id=user_id)
    note_path.parent.mkdir(parents=True, exist_ok=True)
    existed = note_path.exists()
    note_path.write_text(content, encoding="utf-8")

    if user_id is not None:
        rel_path = f"{note_path.parent.name}/{note_path.name}"
        existed = _upsert_user_note_record(
            user_id=user_id,
            subject=note_path.parent.name,
            title=note_path.stem,
            filename=note_path.name,
            note_type="PDF" if content.lstrip().startswith(PDF_SOURCE_MARKER) else "MD",
            rel_path=rel_path,
        )

    action = "Updated existing" if existed else "Saved new"
    return f"{action} note '{note_path.stem}' in subject '{note_path.parent.name}'."


def save_uploaded_file(
    subject: str, filename: str, file_bytes: bytes, user_id: int | None = None
) -> dict[str, str]:
    """Save an uploaded TXT, MD, or PDF file into the user's subject folder."""
    if not filename or not filename.strip():
        raise StudyBuddyError("Please choose a file to upload.", status_code=400)

    ext = Path(filename).suffix.lower()
    if ext not in UPLOAD_EXTENSIONS:
        raise StudyBuddyError(
            "Unsupported file type. Please upload a .txt, .md, or .pdf file.",
            status_code=400,
        )

    title = Path(filename).stem
    if ext == ".pdf":
        # Read the PDF bytes in memory and extract text from every page.
        try:
            reader = PdfReader(io.BytesIO(file_bytes))
            pages_text = [(page.extract_text() or "").strip() for page in reader.pages]
        except Exception as exc:
            raise StudyBuddyError(
                f"Could not read the PDF file '{filename}': {exc}", status_code=400
            ) from exc

        extracted = "\n\n".join(text for text in pages_text if text)
        if not extracted.strip():
            raise StudyBuddyError(
                "This PDF has no extractable text (it may be a scanned image).",
                status_code=400,
            )

        # Save the extracted text as a Markdown file with a hidden PDF marker.
        note_path = get_note_path(subject, title, extension=".md", user_id=user_id)
        note_path.parent.mkdir(parents=True, exist_ok=True)
        existed = note_path.exists()
        note_path.write_text(f"{PDF_SOURCE_MARKER}\n\n{extracted}\n", encoding="utf-8")
        source_type = "PDF"
    else:
        # For TXT and MD files, decode the text and save directly with the original extension.
        try:
            text_content = file_bytes.decode("utf-8")
        except UnicodeDecodeError:
            try:
                text_content = file_bytes.decode("cp1252")
            except UnicodeDecodeError as exc:
                raise StudyBuddyError(
                    "Could not read this text file. Please make sure it is UTF-8 encoded.",
                    status_code=400,
                ) from exc

        if not text_content.strip():
            raise StudyBuddyError("The uploaded file is empty.", status_code=400)

        note_path = get_note_path(subject, title, extension=ext, user_id=user_id)
        note_path.parent.mkdir(parents=True, exist_ok=True)
        existed = note_path.exists()
        note_path.write_text(text_content, encoding="utf-8")
        source_type = "TXT" if ext == ".txt" else "MD"

    if user_id is not None:
        rel_path = f"{note_path.parent.name}/{note_path.name}"
        existed = _upsert_user_note_record(
            user_id=user_id,
            subject=note_path.parent.name,
            title=note_path.stem,
            filename=note_path.name,
            note_type=source_type,
            rel_path=rel_path,
        )

    action = "Updated" if existed else "Saved"
    return {
        "message": f"{action} {source_type} note '{note_path.stem}' in '{note_path.parent.name}'.",
        "subject": note_path.parent.name,
        "title": note_path.stem,
        "type": source_type,
    }


def list_subjects(user_id: int | None = None) -> list[str]:
    """List all subject folders currently stored for a user (or globally if user_id is None)."""
    if user_id is not None:
        db.init_db()
        with db.get_connection() as conn:
            rows = conn.execute(
                "SELECT DISTINCT subject FROM notes WHERE user_id = ? ORDER BY LOWER(subject)",
                (int(user_id),),
            ).fetchall()
        return [str(r["subject"]) for r in rows]

    if not NOTES_DIR.is_dir():
        return []
    return sorted(entry.name for entry in NOTES_DIR.iterdir() if entry.is_dir())


def list_notes(subject: str, user_id: int | None = None) -> list[str]:
    """List all note titles inside a given subject."""
    if user_id is not None:
        safe_subject = sanitize_name(subject, "Subject")
        db.init_db()
        with db.get_connection() as conn:
            rows = conn.execute(
                """
                SELECT title FROM notes
                WHERE user_id = ? AND subject = ?
                ORDER BY LOWER(filename)
                """,
                (int(user_id), safe_subject),
            ).fetchall()
        if not rows:
            raise StudyBuddyError(f"Subject '{safe_subject}' was not found.", status_code=404)
        return [str(r["title"]) for r in rows]

    subject_dir = get_subject_dir(subject)
    if not subject_dir.is_dir():
        raise StudyBuddyError(f"Subject '{subject_dir.name}' was not found.", status_code=404)
    return [file.stem for file in _iter_subject_notes(subject_dir)]


def list_all_notes_grouped(user_id: int | None = None) -> dict[str, list[dict[str, str]]]:
    """Return all saved notes grouped by subject, including each note's type (PDF, TXT, or MD)."""
    if user_id is not None:
        db.init_db()
        with db.get_connection() as conn:
            rows = conn.execute(
                """
                SELECT subject, title, filename, note_type, rel_path
                FROM notes
                WHERE user_id = ?
                ORDER BY LOWER(subject), LOWER(filename)
                """,
                (int(user_id),),
            ).fetchall()
        grouped: dict[str, list[dict[str, str]]] = {}
        for row in rows:
            note_file = _resolve_user_note_file(int(user_id), str(row["rel_path"]))
            if not note_file.is_file():
                continue
            grouped.setdefault(str(row["subject"]), []).append(
                {
                    "title": str(row["title"]),
                    "type": str(row["note_type"]),
                    "filename": str(row["filename"]),
                }
            )
        return grouped

    if not NOTES_DIR.is_dir():
        return {}

    grouped = {}
    for subject_dir in sorted((p for p in NOTES_DIR.iterdir() if p.is_dir()), key=lambda p: p.name.lower()):
        notes_in_subject = []
        for note_path in _iter_subject_notes(subject_dir):
            notes_in_subject.append(
                {
                    "title": note_path.stem,
                    "type": _detect_note_type(note_path),
                    "filename": note_path.name,
                }
            )
        if notes_in_subject:
            grouped[subject_dir.name] = notes_in_subject

    return grouped


def get_note(subject: str, title: str, user_id: int | None = None) -> str:
    """Read and return the content of a specific study note."""
    note_path = find_existing_note_path(subject, title, user_id=user_id)
    return _strip_pdf_marker(note_path.read_text(encoding="utf-8"))


def search_notes(keyword: str, user_id: int | None = None) -> list[dict[str, str]]:
    """Search all notes across every subject for a keyword (case-insensitive)."""
    query = keyword.strip()
    if not query:
        raise StudyBuddyError("Search keyword cannot be empty.", status_code=400)

    matches: list[dict[str, str]] = []
    query_lower = query.lower()

    if user_id is not None:
        db.init_db()
        with db.get_connection() as conn:
            rows = conn.execute(
                """
                SELECT subject, title, rel_path
                FROM notes
                WHERE user_id = ?
                ORDER BY LOWER(subject), LOWER(filename)
                """,
                (int(user_id),),
            ).fetchall()
        for row in rows:
            note_path = _resolve_user_note_file(int(user_id), str(row["rel_path"]))
            if not note_path.is_file():
                continue
            text = _strip_pdf_marker(note_path.read_text(encoding="utf-8"))
            title = str(row["title"])
            if query_lower in title.lower() or query_lower in text.lower():
                matches.append(
                    {
                        "subject": str(row["subject"]),
                        "title": title,
                        "snippet": _make_snippet(text, query),
                    }
                )
        return matches

    if not NOTES_DIR.is_dir():
        return []

    for subject_dir in sorted(p for p in NOTES_DIR.iterdir() if p.is_dir()):
        for note_path in _iter_subject_notes(subject_dir):
            text = _strip_pdf_marker(note_path.read_text(encoding="utf-8"))
            if query_lower in note_path.stem.lower() or query_lower in text.lower():
                matches.append(
                    {
                        "subject": subject_dir.name,
                        "title": note_path.stem,
                        "snippet": _make_snippet(text, query),
                    }
                )

    return matches


def delete_note(subject: str, title: str, user_id: int | None = None) -> str:
    """Delete a specific study note after verifying ownership."""
    if user_id is not None:
        safe_subject = sanitize_name(subject, "Subject")
        safe_title = sanitize_name(title, "Title", strip_ext=True)
        db.init_db()
        with db.get_connection() as conn:
            row = conn.execute(
                """
                SELECT id, rel_path FROM notes
                WHERE user_id = ? AND subject = ? AND title = ?
                """,
                (int(user_id), safe_subject, safe_title),
            ).fetchone()
            if not row:
                raise StudyBuddyError(
                    f"Note '{safe_title}' was not found in subject '{safe_subject}'.",
                    status_code=404,
                )
            note_path = _resolve_user_note_file(int(user_id), str(row["rel_path"]))
            if note_path.is_file():
                note_path.unlink()
            conn.execute(
                "DELETE FROM notes WHERE id = ? AND user_id = ?",
                (int(row["id"]), int(user_id)),
            )
            # Clean up empty subject folder cleanly inside uploads/<user_id>/
            if note_path.parent.is_dir() and not any(note_path.parent.iterdir()):
                try:
                    note_path.parent.rmdir()
                except OSError:
                    pass
        return f"Deleted note '{safe_title}' from subject '{safe_subject}'."

    note_path = find_existing_note_path(subject, title)
    note_path.unlink()
    return f"Deleted note '{note_path.stem}' from subject '{note_path.parent.name}'."


def _collect_subject_sections(
    subject: str, topic: str | None = None, user_id: int | None = None
) -> list[str]:
    """Read and format all matching notes in a subject as Markdown sections."""
    safe_subject = sanitize_name(subject, "Subject")

    if user_id is not None:
        db.init_db()
        with db.get_connection() as conn:
            rows = conn.execute(
                """
                SELECT title, rel_path FROM notes
                WHERE user_id = ? AND subject = ?
                ORDER BY LOWER(filename)
                """,
                (int(user_id), safe_subject),
            ).fetchall()
        note_entries: list[tuple[str, Path]] = []
        for row in rows:
            p = _resolve_user_note_file(int(user_id), str(row["rel_path"]))
            if p.is_file():
                note_entries.append((str(row["title"]), p))
        if not note_entries:
            raise StudyBuddyError(
                f"Subject '{safe_subject}' has no notes yet.", status_code=404
            )
    else:
        subject_dir = get_subject_dir(subject)
        if not subject_dir.is_dir():
            raise StudyBuddyError(f"Subject '{subject_dir.name}' was not found.", status_code=404)

        note_files = _iter_subject_notes(subject_dir)
        if not note_files:
            raise StudyBuddyError(f"Subject '{subject_dir.name}' has no notes yet.", status_code=404)
        note_entries = [(p.stem, p) for p in note_files]

    topic_filter = topic.strip() if topic else ""
    selected_sections: list[str] = []

    for title, note_path in note_entries:
        content = _strip_pdf_marker(note_path.read_text(encoding="utf-8"))
        if topic_filter:
            topic_lower = topic_filter.lower()
            if topic_lower not in title.lower() and topic_lower not in content.lower():
                continue
        selected_sections.append(f"## Note: {title}\n\n{content}")

    if not selected_sections:
        raise StudyBuddyError(
            f"No notes in subject '{safe_subject}' matched the topic '{topic_filter}'.",
            status_code=404,
        )

    return selected_sections


def get_notes_for_quiz(
    subject: str, title: str | None = None, user_id: int | None = None
) -> str:
    """Return raw text for either one specific note or all notes in a subject."""
    clean_title = title.strip() if title else ""
    if clean_title:
        note_path = find_existing_note_path(subject, clean_title, user_id=user_id)
        content = _strip_pdf_marker(note_path.read_text(encoding="utf-8"))
        return f"## Note: {note_path.stem}\n\n{content}"

    return "\n\n---\n\n".join(_collect_subject_sections(subject, user_id=user_id))


def get_quiz_material(
    subject: str, topic: str | None = None, user_id: int | None = None
) -> str:
    """Return study notes for a subject combined into one text for quiz generation."""
    selected_sections = _collect_subject_sections(subject, topic=topic, user_id=user_id)
    instructions = (
        "INSTRUCTIONS FOR AI:\n"
        "Create quiz questions ONLY from the study material below. "
        "Do not use outside facts or assumptions.\n"
    )
    body = "\n\n---\n\n".join(selected_sections)
    return f"{instructions}\n{body}"


def _load_json_data(file_path: Path, expected_type: type) -> Any:
    """Safely load JSON data from disk, returning empty list/dict if missing."""
    if not file_path.is_file():
        return expected_type()

    raw = file_path.read_text(encoding="utf-8").strip()
    if not raw:
        return expected_type()

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise StudyBuddyError(
            f"{file_path.name} is not valid JSON and could not be read.", status_code=500
        ) from exc

    if not isinstance(data, expected_type):
        raise StudyBuddyError(
            f"{file_path.name} has an unexpected format.", status_code=500
        )

    return data


def _save_json_data(file_path: Path, data: Any) -> None:
    """Write Python data to disk as readable JSON."""
    file_path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _load_results(user_id: int | None = None) -> list[dict[str, Any]]:
    """Load saved quiz results from SQLite for user_id (or results.json if user_id is None)."""
    if user_id is not None:
        db.init_db()
        with db.get_connection() as conn:
            rows = conn.execute(
                """
                SELECT subject, score, total, percentage, created_at
                FROM quiz_results
                WHERE user_id = ?
                ORDER BY id ASC
                """,
                (int(user_id),),
            ).fetchall()
        return [
            {
                "subject": str(r["subject"]),
                "score": r["score"],
                "total": r["total"],
                "percentage": r["percentage"],
                "date": str(r["created_at"]),
            }
            for r in rows
        ]
    return _load_json_data(RESULTS_FILE, list)


def _save_results(results: list[dict[str, Any]]) -> None:
    """Write the list of quiz results to results.json in readable JSON format."""
    _save_json_data(RESULTS_FILE, results)


def _compute_subject_averages(results: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Group quiz results by subject and calculate each subject's average percentage."""
    grouped: dict[str, list[float]] = {}
    for entry in results:
        subject = str(entry["subject"])
        percentage = float(entry["percentage"])
        grouped.setdefault(subject, []).append(percentage)

    averages: dict[str, dict[str, Any]] = {}
    for subject in sorted(grouped):
        scores = grouped[subject]
        averages[subject] = {
            "average": round(sum(scores) / len(scores), 2),
            "count": len(scores),
            "best": round(max(scores), 2),
            "latest": round(scores[-1], 2),
        }
    return averages


def save_quiz_result(
    subject: str, score: float, total: float, user_id: int | None = None
) -> str:
    """Save a completed quiz score with the current date and time."""
    safe_subject = sanitize_name(subject, "Subject")

    if isinstance(total, bool) or not isinstance(total, (int, float)) or not math.isfinite(total):
        raise StudyBuddyError("Total must be a valid number.", status_code=400)
    if isinstance(score, bool) or not isinstance(score, (int, float)) or not math.isfinite(score):
        raise StudyBuddyError("Score must be a valid number.", status_code=400)

    if total <= 0:
        raise StudyBuddyError("Total must be greater than 0.", status_code=400)
    if score < 0:
        raise StudyBuddyError("Score cannot be negative.", status_code=400)
    if score > total:
        raise StudyBuddyError("Score cannot be greater than total.", status_code=400)

    percentage = round((score / total) * 100, 2)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if user_id is not None:
        db.init_db()
        with db.get_connection() as conn:
            conn.execute(
                """
                INSERT INTO quiz_results (user_id, subject, score, total, percentage, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (int(user_id), safe_subject, float(score), float(total), percentage, now_str),
            )
    else:
        results = _load_results()
        results.append(
            {
                "subject": safe_subject,
                "score": score,
                "total": total,
                "percentage": percentage,
                "date": now_str,
            }
        )
        _save_results(results)

    return f"Saved quiz result for '{safe_subject}': {score}/{total} ({percentage}%)."


def get_progress(user_id: int | None = None) -> str:
    """Return all past quiz results and the average percentage score for each subject."""
    results = _load_results(user_id=user_id)
    if not results:
        return "No quiz results have been recorded yet."

    averages = _compute_subject_averages(results)
    lines = ["Average Score by Subject:"]
    for subject, stats in averages.items():
        lines.append(f"- {subject}: {stats['average']}% ({stats['count']} quiz/quizzes)")

    lines.append("")
    lines.append("Past Quiz Results:")
    for entry in results:
        lines.append(
            f"- [{entry['date']}] {entry['subject']}: "
            f"{entry['score']}/{entry['total']} ({entry['percentage']}%)"
        )
    return "\n".join(lines)


def get_weak_subjects(user_id: int | None = None) -> str:
    """Return subjects whose average quiz score is below 60%."""
    results = _load_results(user_id=user_id)
    if not results:
        return "No weak subjects found"

    averages = _compute_subject_averages(results)
    weak = [
        f"- {subject}: {stats['average']}% ({stats['count']} quiz/quizzes)"
        for subject, stats in averages.items()
        if stats["average"] < 60
    ]

    if not weak:
        return "No weak subjects found"

    return "Weak subjects (average below 60%):\n" + "\n".join(weak)


def get_progress_summary(user_id: int | None = None) -> dict[str, Any]:
    """Return structured quiz progress stats and history for the web Progress Tracker."""
    results = _load_results(user_id=user_id)
    if not results:
        return {
            "total_quizzes": 0,
            "overall_average": 0.0,
            "per_subject": [],
            "weak_subjects": [],
            "history": [],
        }

    averages = _compute_subject_averages(results)
    all_percentages = [float(entry["percentage"]) for entry in results]
    overall_average = round(sum(all_percentages) / len(all_percentages), 2)

    per_subject = [
        {
            "subject": subject,
            "attempts": stats["count"],
            "average": stats["average"],
            "best": stats["best"],
            "latest": stats["latest"],
        }
        for subject, stats in averages.items()
    ]

    weak_subjects = [
        item["subject"] for item in per_subject if item["average"] < 60
    ]

    # Return the last 10 quiz attempts, newest first.
    history = list(reversed(results[-10:]))

    return {
        "total_quizzes": len(results),
        "overall_average": overall_average,
        "per_subject": per_subject,
        "weak_subjects": weak_subjects,
        "history": history,
    }


def save_wrong_answer(
    subject: str,
    question: str,
    correct_answer: str,
    explanation: str,
    user_id: int | None = None,
) -> dict[str, str]:
    """Save an incorrectly answered quiz question."""
    safe_subject = sanitize_name(subject, "Subject")
    clean_q = question.strip()
    clean_ans = correct_answer.strip()
    clean_exp = explanation.strip()

    if not clean_q or not clean_ans:
        raise StudyBuddyError(
            "Question and correct answer are required to log a wrong answer.",
            status_code=400,
        )

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = {
        "subject": safe_subject,
        "question": clean_q,
        "correct_answer": clean_ans,
        "explanation": clean_exp,
        "date": now_str,
    }
    if user_id is not None:
        db.init_db()
        with db.get_connection() as conn:
            conn.execute(
                """
                INSERT INTO wrong_answers (user_id, subject, question, correct_answer, explanation, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (int(user_id), safe_subject, clean_q, clean_ans, clean_exp, now_str),
            )
        return entry

    wrong_list = _load_json_data(WRONG_ANSWERS_FILE, list)
    wrong_list.append(entry)
    _save_json_data(WRONG_ANSWERS_FILE, wrong_list)
    return entry


def get_wrong_answers(subject: str, user_id: int | None = None) -> list[dict[str, str]]:
    """Return saved wrong answers for a given subject."""
    safe_subject = sanitize_name(subject, "Subject")
    if user_id is not None:
        db.init_db()
        with db.get_connection() as conn:
            rows = conn.execute(
                """
                SELECT subject, question, correct_answer, explanation, created_at
                FROM wrong_answers
                WHERE user_id = ? AND subject = ?
                ORDER BY id ASC
                """,
                (int(user_id), safe_subject),
            ).fetchall()
        return [
            {
                "subject": str(r["subject"]),
                "question": str(r["question"]),
                "correct_answer": str(r["correct_answer"]),
                "explanation": str(r["explanation"]),
                "date": str(r["created_at"]),
            }
            for r in rows
        ]

    wrong_list = _load_json_data(WRONG_ANSWERS_FILE, list)
    return [item for item in wrong_list if item.get("subject") == safe_subject]


def _is_weak_subject(subject: str, weak_names_lower: set[str]) -> bool:
    """Check whether a subject matches a weak subject from results.json."""
    if subject.strip().lower() in weak_names_lower:
        return True
    try:
        return sanitize_name(subject, "Subject").lower() in weak_names_lower
    except StudyBuddyError:
        return False


def build_study_plan(
    exam_date_str: str,
    subjects_input: list[str] | str,
    hours_per_day: float,
    user_id: int | None = None,
) -> dict[str, Any]:
    """Build a day-by-day study plan by code, giving extra days to weak subjects (<60%)."""
    clean_date = str(exam_date_str or "").strip()
    try:
        exam_date = datetime.strptime(clean_date, "%Y-%m-%d").date()
    except ValueError as exc:
        raise StudyBuddyError("Please enter a valid exam date (YYYY-MM-DD).", status_code=400) from exc

    today = date.today()
    if exam_date < today:
        raise StudyBuddyError("Exam date cannot be in the past.", status_code=400)

    if isinstance(subjects_input, str):
        raw_subjects = [s.strip() for s in subjects_input.split(",") if s.strip()]
    elif isinstance(subjects_input, list):
        raw_subjects = [str(s).strip() for s in subjects_input if str(s).strip()]
    else:
        raw_subjects = []

    # Deduplicate subjects while preserving order.
    subjects: list[str] = []
    seen: set[str] = set()
    for subj in raw_subjects:
        if subj.lower() not in seen:
            seen.add(subj.lower())
            subjects.append(subj)

    if not subjects:
        raise StudyBuddyError("Please enter at least one subject for your study plan.", status_code=400)

    if isinstance(hours_per_day, bool) or not isinstance(hours_per_day, (int, float)) or not math.isfinite(hours_per_day):
        raise StudyBuddyError("Hours per day must be a valid number.", status_code=400)
    if hours_per_day <= 0 or hours_per_day > 24:
        raise StudyBuddyError("Hours per day must be greater than 0 and at most 24.", status_code=400)

    # Cap generated plan length at 90 days so huge future dates stay manageable.
    total_days = min(90, max(1, (exam_date - today).days))

    progress = get_progress_summary(user_id=user_id)
    weak_names_lower = {str(s).lower() for s in progress.get("weak_subjects", [])}
    weak_flags = {subj: _is_weak_subject(subj, weak_names_lower) for subj in subjects}

    days: list[dict[str, Any]] = []

    if total_days >= len(subjects):
        # Start with 1 day per subject, then allocate extra days weighted 2x for weak subjects.
        day_counts = {subj: 1 for subj in subjects}
        remaining = total_days - len(subjects)
        weights = {subj: (2 if weak_flags[subj] else 1) for subj in subjects}
        total_weight = sum(weights.values())

        # Assign proportional extra days, then distribute any remainder prioritizing weak subjects.
        assigned = 0
        for subj in subjects:
            extra = (remaining * weights[subj]) // total_weight
            day_counts[subj] += extra
            assigned += extra

        leftover = remaining - assigned
        priority_order = sorted(subjects, key=lambda s: (not weak_flags[s], subjects.index(s)))
        idx = 0
        while leftover > 0:
            subj = priority_order[idx % len(priority_order)]
            day_counts[subj] += 1
            leftover -= 1
            idx += 1

        # Interleave subjects day-by-day so study sessions stay balanced across days.
        day_num = 1
        counts_left = dict(day_counts)
        while day_num <= total_days:
            for subj in priority_order:
                if counts_left[subj] > 0 and day_num <= total_days:
                    day_date = (today + timedelta(days=day_num - 1)).strftime("%Y-%m-%d")
                    is_weak = weak_flags[subj]
                    hrs = round(float(hours_per_day), 1)
                    days.append(
                        {
                            "day": day_num,
                            "date": day_date,
                            "tasks": [
                                {
                                    "id": f"d{day_num}-t1",
                                    "subject": subj,
                                    "hours": hrs,
                                    "is_weak": is_weak,
                                    "label": (
                                        f"Priority revision (weak <60%): {subj} — {hrs:g} hrs"
                                        if is_weak
                                        else f"Study & practice: {subj} — {hrs:g} hrs"
                                    ),
                                    "done": False,
                                }
                            ],
                        }
                    )
                    counts_left[subj] -= 1
                    day_num += 1
    else:
        # Fewer days than subjects: spread all subjects across the available days, giving weak subjects more hours.
        buckets: list[list[str]] = [[] for _ in range(total_days)]
        for i, subj in enumerate(subjects):
            buckets[i % total_days].append(subj)

        for day_idx, day_subjects in enumerate(buckets):
            day_num = day_idx + 1
            day_date = (today + timedelta(days=day_idx)).strftime("%Y-%m-%d")
            weight_sum = sum(2 if weak_flags[s] else 1 for s in day_subjects)
            tasks = []
            for t_idx, subj in enumerate(day_subjects, start=1):
                is_weak = weak_flags[subj]
                w = 2 if is_weak else 1
                hrs = round((float(hours_per_day) * w) / weight_sum, 1)
                tasks.append(
                    {
                        "id": f"d{day_num}-t{t_idx}",
                        "subject": subj,
                        "hours": hrs,
                        "is_weak": is_weak,
                        "label": (
                            f"Priority revision (weak <60%): {subj} — {hrs:g} hrs"
                            if is_weak
                            else f"Study & practice: {subj} — {hrs:g} hrs"
                        ),
                        "done": False,
                    }
                )
            days.append({"day": day_num, "date": day_date, "tasks": tasks})

    plan = {
        "exam_date": clean_date,
        "hours_per_day": round(float(hours_per_day), 1),
        "subjects": subjects,
        "weak_subjects": [s for s in subjects if weak_flags[s]],
        "days": days,
    }
    if user_id is not None:
        db.init_db()
        with db.get_connection() as conn:
            conn.execute(
                """
                INSERT INTO planner_plans (user_id, plan_json, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    plan_json = excluded.plan_json,
                    updated_at = excluded.updated_at
                """,
                (int(user_id), json.dumps(plan), db.utc_now_iso()),
            )
    else:
        _save_json_data(PLANNER_FILE, plan)
    return plan


def get_study_plan(user_id: int | None = None) -> dict[str, Any] | None:
    """Return the saved study plan for the user, or None if not created yet."""
    if user_id is not None:
        db.init_db()
        with db.get_connection() as conn:
            row = conn.execute(
                "SELECT plan_json FROM planner_plans WHERE user_id = ?",
                (int(user_id),),
            ).fetchone()
        if not row:
            return None
        try:
            data = json.loads(str(row["plan_json"]))
        except json.JSONDecodeError:
            return None
        return data if isinstance(data, dict) and data.get("days") else None

    data = _load_json_data(PLANNER_FILE, dict)
    return data if data.get("days") else None


def toggle_planner_task(
    task_id: str, done: bool, user_id: int | None = None
) -> dict[str, Any]:
    """Update a planner task's checkbox state and save it back."""
    plan = get_study_plan(user_id=user_id)
    if not plan:
        raise StudyBuddyError("No study plan found yet.", status_code=404)

    found = False
    for day in plan.get("days", []):
        for task in day.get("tasks", []):
            if task.get("id") == task_id:
                task["done"] = bool(done)
                found = True
                break
        if found:
            break

    if not found:
        raise StudyBuddyError(f"Planner task '{task_id}' was not found.", status_code=404)

    if user_id is not None:
        db.init_db()
        with db.get_connection() as conn:
            conn.execute(
                """
                UPDATE planner_plans
                SET plan_json = ?, updated_at = ?
                WHERE user_id = ?
                """,
                (json.dumps(plan), db.utc_now_iso(), int(user_id)),
            )
    else:
        _save_json_data(PLANNER_FILE, plan)
    return plan


def record_activity(
    activity_date: date | None = None, user_id: int | None = None
) -> dict[str, Any]:
    """Record today's study activity date and return updated streak stats."""
    target = (activity_date or date.today()).strftime("%Y-%m-%d")
    if user_id is not None:
        db.init_db()
        with db.get_connection() as conn:
            conn.execute(
                """
                INSERT OR IGNORE INTO activity_dates (user_id, activity_date)
                VALUES (?, ?)
                """,
                (int(user_id), target),
            )
        return get_streak_summary(user_id=user_id)

    dates = _load_json_data(ACTIVITY_FILE, list)
    unique_dates = sorted({str(d) for d in dates if str(d).strip()} | {target})
    _save_json_data(ACTIVITY_FILE, unique_dates)
    return get_streak_summary()


def get_streak_summary(user_id: int | None = None) -> dict[str, Any]:
    """Compute current streak, longest streak, and 7-day activity dots."""
    if user_id is not None:
        db.init_db()
        with db.get_connection() as conn:
            rows = conn.execute(
                "SELECT activity_date FROM activity_dates WHERE user_id = ?",
                (int(user_id),),
            ).fetchall()
        raw_dates = [str(r["activity_date"]) for r in rows]
    else:
        raw_dates = _load_json_data(ACTIVITY_FILE, list)

    parsed_dates: set[date] = set()
    for d in raw_dates:
        try:
            parsed_dates.add(datetime.strptime(str(d), "%Y-%m-%d").date())
        except ValueError:
            continue

    today = date.today()
    yesterday = today - timedelta(days=1)

    # Calculate current consecutive streak ending today (or yesterday if not active today yet).
    current_streak = 0
    cursor = today if today in parsed_dates else (yesterday if yesterday in parsed_dates else None)
    while cursor is not None and cursor in parsed_dates:
        current_streak += 1
        cursor -= timedelta(days=1)

    # Calculate longest streak across all recorded dates.
    longest_streak = 0
    run = 0
    prev: date | None = None
    for d in sorted(parsed_dates):
        if prev is not None and d == prev + timedelta(days=1):
            run += 1
        else:
            run = 1
        longest_streak = max(longest_streak, run)
        prev = d

    last_7_days = []
    for offset in range(6, -1, -1):
        d = today - timedelta(days=offset)
        last_7_days.append(
            {
                "date": d.strftime("%Y-%m-%d"),
                "label": d.strftime("%a"),
                "active": d in parsed_dates,
            }
        )

    return {
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "active_today": today in parsed_dates,
        "last_7_days": last_7_days,
    }


def get_user_hero_stats(user_id: int) -> dict[str, Any]:
    """Compute per-user overview stats for the Hero and Progress sections."""
    grouped = list_all_notes_grouped(user_id=user_id)
    subject_names = list(grouped.keys())
    note_count = sum(len(items) for items in grouped.values())
    progress = get_progress_summary(user_id=user_id)
    streak = get_streak_summary(user_id=user_id)

    latest_subject = "Ready"
    db.init_db()
    with db.get_connection() as conn:
        latest_row = conn.execute(
            """
            SELECT subject FROM notes
            WHERE user_id = ?
            ORDER BY updated_at DESC, id DESC
            LIMIT 1
            """,
            (int(user_id),),
        ).fetchone()
    if latest_row:
        latest_subject = str(latest_row["subject"])

    return {
        "note_count": note_count,
        "subject_count": len(subject_names),
        "latest_subject": latest_subject,
        "total_quizzes": progress["total_quizzes"],
        "overall_average": progress["overall_average"],
        "current_streak": streak["current_streak"],
    }
