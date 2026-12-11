# Standard library imports for JSON parsing, file paths, regex, timing, and environment variables.
import json
import os
import re
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

# Import load_dotenv to read environment variables (like GEMINI_API_KEY) from .env.
from dotenv import load_dotenv
# Import Flask tools to build the web server, render HTML, and return JSON responses.
from flask import Flask, jsonify, render_template, request
# Import the official Google GenAI SDK to call Gemini.
from google import genai
from google.genai import types

# Import our shared notes helper module so Flask and the MCP server share one source of truth.
import notes_core
from notes_core import StudyBuddyError

# Load variables from .env if the file exists.
load_dotenv()

# Gemini model used for quiz generation (change this single variable to switch models).
GEMINI_MODEL = "gemini-3.5-flash-lite"
# Backup Gemini model used if the main model is unavailable or overloaded.
GEMINI_FALLBACK_MODEL = "gemini-2.5-flash-lite"
# Maximum number of characters sent from your notes to Gemini in one request.
MAX_NOTE_CHARS = 20000
# Wait times (in seconds) between retries when Gemini returns 503 or 429 errors.
GEMINI_RETRY_DELAYS = (2, 4, 8)
# Maximum allowed upload size in megabytes (change this single number to adjust the limit).
MAX_UPLOAD_MB = 200

# Create the Flask web application.
app = Flask(__name__)
# Limit uploaded files so huge files cannot crash the server.
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024


def _create_gemini_client() -> genai.Client:
    """Create a Gemini API client using GEMINI_API_KEY from .env."""
    # Re-load .env in case the user updated the key while the app was running.
    load_dotenv(override=False)
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key or api_key == "your_key_here":
        raise StudyBuddyError(
            "GEMINI_API_KEY is missing or still set to 'your_key_here' in .env. "
            "Please add your real Gemini API key and try again.",
            status_code=400,
        )

    return genai.Client(api_key=api_key)


def _is_retryable_gemini_error(exc: Exception) -> bool:
    """Return True when Gemini responds with a temporary 503 (busy) or 429 (rate limit) error."""
    # google-genai APIError objects store the HTTP status in .code.
    code = getattr(exc, "code", None)
    if code in (429, 503):
        return True

    # Also check the error text in case the status code appears in the message.
    text = str(exc).upper()
    return any(token in text for token in ("503", "429", "UNAVAILABLE", "RESOURCE_EXHAUSTED"))


def _call_gemini_with_retries(
    client: genai.Client,
    model_name: str,
    prompt: str,
    json_mode: bool = True,
) -> str:
    """Call Gemini and retry up to 3 times (waiting 2s, 4s, 8s) on 503 or 429 errors."""
    config = (
        types.GenerateContentConfig(response_mime_type="application/json")
        if json_mode
        else None
    )

    # Total tries = 1 initial try + 3 retries = 4 tries.
    for retry_index in range(len(GEMINI_RETRY_DELAYS) + 1):
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=config,
            )
            return response.text or ""
        except Exception as exc:
            is_last_try = retry_index >= len(GEMINI_RETRY_DELAYS)
            if not _is_retryable_gemini_error(exc) or is_last_try:
                raise

            # Wait 2s after try 1, 4s after try 2, and 8s after try 3.
            wait_seconds = GEMINI_RETRY_DELAYS[retry_index]
            time.sleep(wait_seconds)

    raise RuntimeError("Gemini retries exhausted.")


def _strip_code_fences(raw_text: str) -> str:
    """Remove ```json ... ``` markdown code fences if Gemini wraps its response in them."""
    cleaned = raw_text.strip()
    match = re.match(r"^```(?:json)?\s*(.*?)\s*```$", cleaned, flags=re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return cleaned


def _load_study_material(subject: str, title: str | None = None) -> tuple[str, str, bool]:
    """Load note text for a subject (or single note) and limit it to MAX_NOTE_CHARS."""
    raw_notes = notes_core.get_notes_for_quiz(subject, title)
    if not raw_notes.strip():
        raise StudyBuddyError("The selected notes are empty.", status_code=400)
    truncated = len(raw_notes) > MAX_NOTE_CHARS
    safe_subject = notes_core.sanitize_name(subject, "Subject")
    return safe_subject, raw_notes[:MAX_NOTE_CHARS], truncated


def _run_gemini_prompt(
    prompt_builder: Callable[[bool], str],
    parser: Callable[[str], Any] | None = None,
    json_mode: bool = True,
) -> Any:
    """One reusable Gemini helper for all AI features.

    Handles API key validation, 503/429 retries, fallback model,
    markdown code fence removal, and one retry on invalid JSON.
    """
    client = _create_gemini_client()
    last_json_error: Exception | None = None
    had_api_failure = False

    for model_name in (GEMINI_MODEL, GEMINI_FALLBACK_MODEL):
        attempts = 2 if (json_mode and parser is not None) else 1
        for attempt in range(attempts):
            prompt = prompt_builder(attempt == 1)
            try:
                raw_response = _call_gemini_with_retries(
                    client, model_name, prompt, json_mode=json_mode
                )
            except Exception:
                had_api_failure = True
                break

            if parser is None:
                text = raw_response.strip()
                if not text:
                    had_api_failure = True
                    break
                return text

            try:
                cleaned = _strip_code_fences(raw_response) if json_mode else raw_response
                return parser(cleaned)
            except (ValueError, json.JSONDecodeError) as exc:
                last_json_error = exc

    if had_api_failure or last_json_error is None:
        raise StudyBuddyError(
            "Gemini is busy right now. Please try again in a minute.",
            status_code=503,
        )

    raise StudyBuddyError(
        f"Gemini returned invalid data after retrying ({last_json_error}). Please try again.",
        status_code=502,
    )


def _parse_quiz_json(raw_text: str) -> list[dict[str, Any]]:
    """Parse and validate the quiz JSON returned by Gemini."""
    cleaned = _strip_code_fences(raw_text)
    if not cleaned:
        raise ValueError("Empty response from Gemini.")

    parsed = json.loads(cleaned)

    # Support either a top-level list [...] or {"questions": [...]}.
    if isinstance(parsed, dict) and isinstance(parsed.get("questions"), list):
        parsed = parsed["questions"]

    if not isinstance(parsed, list) or len(parsed) == 0:
        raise ValueError("Quiz JSON must be a non-empty list of questions.")

    validated: list[dict[str, Any]] = []
    letters = ("A", "B", "C", "D")

    for item in parsed:
        if not isinstance(item, dict):
            raise ValueError("Each question must be a JSON object.")

        question_text = str(item.get("question", "")).strip()
        explanation_text = str(item.get("explanation", "")).strip()
        raw_options = item.get("options")
        raw_answer = str(item.get("answer", "")).strip().upper()

        # Normalize options into a dictionary with keys A, B, C, D.
        if isinstance(raw_options, dict):
            options = {
                letter: str(raw_options.get(letter, "")).strip()
                for letter in letters
            }
        elif isinstance(raw_options, list) and len(raw_options) == 4:
            options = {
                letter: str(raw_options[idx]).strip()
                for idx, letter in enumerate(letters)
            }
        else:
            raise ValueError("Each question must provide 4 options (A-D).")

        # Extract the answer letter if Gemini wrote something like "A" or "A)".
        if raw_answer and raw_answer[0] in letters and (len(raw_answer) == 1 or raw_answer[1] in ").: "):
            answer_letter = raw_answer[0]
        else:
            raise ValueError(f"Invalid answer letter: {raw_answer!r}")

        if not question_text or not explanation_text or any(not v for v in options.values()):
            raise ValueError("Question, options A-D, and explanation cannot be empty.")

        validated.append(
            {
                "question": question_text,
                "options": options,
                "answer": answer_letter,
                "explanation": explanation_text,
            }
        )

    return validated


def _build_quiz_prompt(material: str, num_questions: int, difficulty: str, strict_retry: bool = False) -> str:
    """Build the prompt sent to Gemini for generating multiple-choice quiz questions."""
    difficulty_guides = {
        "easy": "easy (direct recall of facts and definitions stated in the notes)",
        "medium": "medium (understanding concepts and relationships from the notes)",
        "hard": "hard (application and reasoning based on the notes)",
    }

    retry_note = (
        "\nIMPORTANT: Your previous response was not valid JSON. Return ONLY raw JSON with no markdown or commentary.\n"
        if strict_retry
        else ""
    )

    return f"""Create {num_questions} multiple-choice quiz questions ONLY from the study notes below.
Never use outside facts or knowledge that are not in the notes.
Difficulty level: {difficulty_guides[difficulty]}.
{retry_note}
Return ONLY valid JSON (an array of {num_questions} objects) using this exact structure:
[
  {{
    "question": "Question text here?",
    "options": {{
      "A": "First option",
      "B": "Second option",
      "C": "Third option",
      "D": "Fourth option"
    }},
    "answer": "A",
    "explanation": "One-line explanation based strictly on the notes."
  }}
]

Study Notes:
{material}
"""


@app.errorhandler(StudyBuddyError)
def handle_study_buddy_error(error: StudyBuddyError):
    """Return a clean JSON error response whenever note validation or file handling fails."""
    return jsonify({"error": error.message}), error.status_code


@app.errorhandler(413)
def handle_file_too_large(_error):
    """Return a clear JSON message if an uploaded file exceeds the upload size limit."""
    return jsonify({"error": f"File is too large. Maximum size is {MAX_UPLOAD_MB} MB."}), 413


@app.route("/")
def index():
    """Serve the main single-page web interface."""
    return render_template("index.html")


@app.route("/api/notes", methods=["GET"])
def api_list_notes():
    """Return all saved notes grouped by subject as JSON."""
    grouped_notes = notes_core.list_all_notes_grouped()
    return jsonify({"notes": grouped_notes})


@app.route("/api/upload", methods=["POST"])
def api_upload_note():
    """Handle TXT, MD, or PDF note uploads, using the file name if no subject is given."""
    subject = request.form.get("subject", "").strip()
    uploaded_file = request.files.get("file")

    # Make sure a file was actually selected in the form.
    if uploaded_file is None or not uploaded_file.filename:
        raise StudyBuddyError("Please choose a TXT, MD, or PDF file to upload.", status_code=400)

    # If no subject was provided, use the uploaded file's name (without extension) as the subject.
    if not subject:
        subject = Path(uploaded_file.filename).stem

    # Read the raw bytes from the uploaded file and let notes_core process and save it.
    file_bytes = uploaded_file.read()
    result = notes_core.save_uploaded_file(subject, uploaded_file.filename, file_bytes)
    return jsonify(result), 201


@app.route("/api/notes/<subject>/<title>", methods=["DELETE"])
def api_delete_note(subject: str, title: str):
    """Delete a specific note from notes/<subject>/ and return a confirmation message."""
    message = notes_core.delete_note(subject, title)
    return jsonify({"message": message})


@app.route("/api/quiz/generate", methods=["POST"])
def api_generate_quiz():
    """Generate multiple-choice quiz questions from saved notes using Gemini."""
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", ""))
    note_title = data.get("title")
    difficulty = str(data.get("difficulty", "medium")).strip().lower()

    # Validate number of questions.
    try:
        num_questions = int(data.get("num_questions", 5))
    except (TypeError, ValueError) as exc:
        raise StudyBuddyError("Number of questions must be a whole number.", status_code=400) from exc

    if num_questions < 1 or num_questions > 20:
        raise StudyBuddyError("Number of questions must be between 1 and 20.", status_code=400)

    if difficulty not in {"easy", "medium", "hard"}:
        raise StudyBuddyError("Difficulty must be 'easy', 'medium', or 'hard'.", status_code=400)

    # Read and trim the selected notes to at most MAX_NOTE_CHARS.
    safe_subject, material, truncated = _load_study_material(subject, note_title)

    questions = _run_gemini_prompt(
        prompt_builder=lambda strict: _build_quiz_prompt(
            material=material,
            num_questions=num_questions,
            difficulty=difficulty,
            strict_retry=strict,
        ),
        parser=_parse_quiz_json,
        json_mode=True,
    )
    return jsonify(
        {
            "subject": safe_subject,
            "questions": questions,
            "truncated": truncated,
        }
    )


def _parse_summary_json(cleaned_text: str) -> dict[str, Any]:
    """Parse and validate {overview, key_points} returned by Gemini."""
    if not cleaned_text:
        raise ValueError("Empty response from Gemini.")
    parsed = json.loads(cleaned_text)
    if not isinstance(parsed, dict):
        raise ValueError("Summary response must be a JSON object.")

    overview = str(parsed.get("overview", "")).strip()
    raw_points = parsed.get("key_points")
    if not overview or not isinstance(raw_points, list):
        raise ValueError("Summary must include 'overview' and a list of 'key_points'.")

    key_points = [str(point).strip() for point in raw_points if str(point).strip()]
    if not key_points:
        raise ValueError("Summary key_points cannot be empty.")

    return {"overview": overview, "key_points": key_points[:8]}


def _parse_glossary_json(cleaned_text: str) -> list[dict[str, str]]:
    """Parse and validate [{term, definition}] returned by Gemini."""
    if not cleaned_text:
        raise ValueError("Empty response from Gemini.")
    parsed = json.loads(cleaned_text)
    if isinstance(parsed, dict) and isinstance(parsed.get("terms"), list):
        parsed = parsed["terms"]
    if not isinstance(parsed, list) or not parsed:
        raise ValueError("Glossary must be a non-empty JSON list.")

    terms: list[dict[str, str]] = []
    for item in parsed:
        if not isinstance(item, dict):
            raise ValueError("Each glossary item must be a JSON object.")
        term = str(item.get("term", "")).strip()
        definition = str(item.get("definition", "")).strip()
        if not term or not definition:
            raise ValueError("Each glossary item needs a non-empty term and definition.")
        terms.append({"term": term, "definition": definition})
    return terms


def _parse_flashcards_json(cleaned_text: str) -> list[dict[str, str]]:
    """Parse and validate [{front, back}] flashcards returned by Gemini."""
    if not cleaned_text:
        raise ValueError("Empty response from Gemini.")
    parsed = json.loads(cleaned_text)
    if isinstance(parsed, dict) and isinstance(parsed.get("cards"), list):
        parsed = parsed["cards"]
    if not isinstance(parsed, list) or not parsed:
        raise ValueError("Flashcards must be a non-empty JSON list.")

    cards: list[dict[str, str]] = []
    for item in parsed:
        if not isinstance(item, dict):
            raise ValueError("Each flashcard must be a JSON object.")
        front = str(item.get("front", "")).strip()
        back = str(item.get("back", "")).strip()
        if not front or not back:
            raise ValueError("Each flashcard needs both front and back text.")
        cards.append({"front": front, "back": back})
    return cards


@app.route("/api/summary", methods=["POST"])
def api_generate_summary():
    """Generate a study overview and 5-8 key points ONLY from the selected notes."""
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", ""))
    note_title = data.get("title")
    safe_subject, material, truncated = _load_study_material(subject, note_title)

    def build_prompt(strict_retry: bool) -> str:
        retry_note = "\nIMPORTANT: Return ONLY raw JSON with no markdown.\n" if strict_retry else ""
        return f"""Summarize the study notes below using ONLY the provided notes.
Never add outside facts or information not written in the notes.
{retry_note}
Return ONLY valid JSON with this exact format:
{{
  "overview": "A clear 2-4 sentence overview based strictly on the notes.",
  "key_points": [
    "Key point 1",
    "Key point 2"
  ]
}}
Include between 5 and 8 concise key_points.

Study Notes:
{material}
"""

    summary = _run_gemini_prompt(build_prompt, parser=_parse_summary_json, json_mode=True)
    notes_core.record_activity()
    return jsonify({"subject": safe_subject, "truncated": truncated, **summary})


@app.route("/api/glossary", methods=["POST"])
def api_generate_glossary():
    """Generate a key terms glossary ({term, definition}) ONLY from the selected notes."""
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", ""))
    note_title = data.get("title")
    safe_subject, material, truncated = _load_study_material(subject, note_title)

    def build_prompt(strict_retry: bool) -> str:
        retry_note = "\nIMPORTANT: Return ONLY raw JSON with no markdown.\n" if strict_retry else ""
        return f"""Extract important key terms and their definitions using ONLY the study notes below.
Never use outside knowledge.
{retry_note}
Return ONLY valid JSON as an array of objects:
[
  {{
    "term": "Term name",
    "definition": "Clear definition from the notes."
  }}
]

Study Notes:
{material}
"""

    terms = _run_gemini_prompt(build_prompt, parser=_parse_glossary_json, json_mode=True)
    return jsonify({"subject": safe_subject, "terms": terms, "truncated": truncated})


@app.route("/api/flashcards", methods=["POST"])
def api_generate_flashcards():
    """Generate study flashcards ({front, back}) ONLY from the selected notes."""
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", ""))
    note_title = data.get("title")

    try:
        count = int(data.get("count", 10))
    except (TypeError, ValueError) as exc:
        raise StudyBuddyError("Flashcard count must be 5, 10, or 15.", status_code=400) from exc

    if count not in (5, 10, 15):
        raise StudyBuddyError("Flashcard count must be 5, 10, or 15.", status_code=400)

    safe_subject, material, truncated = _load_study_material(subject, note_title)

    def build_prompt(strict_retry: bool) -> str:
        retry_note = "\nIMPORTANT: Return ONLY raw JSON with no markdown.\n" if strict_retry else ""
        return f"""Create {count} study flashcards using ONLY the study notes below.
Never include facts that are not in the notes.
{retry_note}
Return ONLY valid JSON as an array of {count} objects:
[
  {{
    "front": "Prompt or question for the front of the card",
    "back": "Concise answer from the notes for the back of the card"
  }}
]

Study Notes:
{material}
"""

    cards = _run_gemini_prompt(build_prompt, parser=_parse_flashcards_json, json_mode=True)
    notes_core.record_activity()
    return jsonify({"subject": safe_subject, "cards": cards, "truncated": truncated})


@app.route("/api/chat", methods=["POST"])
def api_ask_notes_chat():
    """Answer a student's chat question using ONLY the selected subject's notes."""
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", ""))
    question = str(data.get("question", "")).strip()
    raw_history = data.get("history") or []

    if not question:
        raise StudyBuddyError("Please enter a question to ask your notes.", status_code=400)

    safe_subject, material, truncated = _load_study_material(subject)

    # Keep only the last 6 messages of conversation history.
    recent_history: list[str] = []
    if isinstance(raw_history, list):
        for msg in raw_history[-6:]:
            if not isinstance(msg, dict):
                continue
            role = "Student" if msg.get("role") == "user" else "Tutor"
            text = str(msg.get("text", "")).strip()
            if text:
                recent_history.append(f"{role}: {text}")

    history_block = "\n".join(recent_history) if recent_history else "No prior messages."

    def build_prompt(_strict_retry: bool) -> str:
        return f"""You are a helpful study tutor. Answer the student's question using ONLY the study notes below.
Never use outside facts or knowledge not present in the notes.
If the answer is not in the notes, reply with this exact sentence:
"I couldn't find that in your notes."

Recent Conversation:
{history_block}

Student's New Question:
{question}

Study Notes:
{material}
"""

    answer = _run_gemini_prompt(build_prompt, parser=None, json_mode=False)
    notes_core.record_activity()
    return jsonify({"subject": safe_subject, "answer": answer, "truncated": truncated})


def _parse_exam_questions_json(cleaned_text: str) -> list[dict[str, str]]:
    """Parse and validate 3 short-answer + 2 long-answer exam questions."""
    if not cleaned_text:
        raise ValueError("Empty response from Gemini.")
    parsed = json.loads(cleaned_text)
    if isinstance(parsed, dict) and isinstance(parsed.get("questions"), list):
        parsed = parsed["questions"]
    if not isinstance(parsed, list) or not parsed:
        raise ValueError("Exam questions must be a non-empty JSON list.")

    questions: list[dict[str, str]] = []
    for item in parsed:
        if not isinstance(item, dict):
            raise ValueError("Each exam question must be a JSON object.")
        q_type = str(item.get("type", "short")).strip().lower()
        if q_type not in ("short", "long"):
            q_type = "long" if "long" in q_type else "short"
        q_text = str(item.get("question", "")).strip()
        if not q_text:
            raise ValueError("Exam question text cannot be empty.")
        questions.append({"type": q_type, "question": q_text})
    return questions


def _parse_exam_grade_json(cleaned_text: str) -> dict[str, Any]:
    """Parse and validate exam grading JSON {score, feedback, model_answer}."""
    if not cleaned_text:
        raise ValueError("Empty response from Gemini.")
    parsed = json.loads(cleaned_text)
    if not isinstance(parsed, dict):
        raise ValueError("Exam grade must be a JSON object.")

    raw_score = parsed.get("score")
    if isinstance(raw_score, bool) or not isinstance(raw_score, (int, float)):
        raw_score = float(str(raw_score))
    score = max(0, min(10, round(float(raw_score), 1)))
    feedback = str(parsed.get("feedback", "")).strip()
    model_answer = str(parsed.get("model_answer", "")).strip()

    if not feedback or not model_answer:
        raise ValueError("Grade response must include feedback and model_answer.")
    return {"score": score, "feedback": feedback, "model_answer": model_answer}


def _parse_revision_json(cleaned_text: str) -> dict[str, Any]:
    """Parse and validate weak-topic revision sheet JSON."""
    if not cleaned_text:
        raise ValueError("Empty response from Gemini.")
    parsed = json.loads(cleaned_text)
    if not isinstance(parsed, dict):
        raise ValueError("Revision sheet must be a JSON object.")

    raw_topics = parsed.get("topics_to_revise") or []
    raw_explanations = parsed.get("explanations") or []
    raw_practice = parsed.get("practice_questions") or []

    topics = [str(t).strip() for t in raw_topics if str(t).strip()]
    explanations = [
        {
            "topic": str(item.get("topic", "")).strip(),
            "explanation": str(item.get("explanation", "")).strip(),
        }
        for item in raw_explanations
        if isinstance(item, dict)
        and str(item.get("topic", "")).strip()
        and str(item.get("explanation", "")).strip()
    ]
    practice_questions = [
        {
            "question": str(item.get("question", "")).strip(),
            "answer": str(item.get("answer", "")).strip(),
        }
        for item in raw_practice
        if isinstance(item, dict)
        and str(item.get("question", "")).strip()
        and str(item.get("answer", "")).strip()
    ]

    if not topics or not explanations or not practice_questions:
        raise ValueError("Revision sheet must include topics_to_revise, explanations, and practice_questions.")

    return {
        "topics_to_revise": topics,
        "explanations": explanations,
        "practice_questions": practice_questions[:3],
    }


@app.route("/api/exam/generate", methods=["POST"])
def api_exam_generate():
    """Generate 3 short-answer and 2 long-answer exam questions ONLY from the notes."""
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", ""))
    note_title = data.get("title")
    safe_subject, material, truncated = _load_study_material(subject, note_title)

    def build_prompt(strict_retry: bool) -> str:
        retry_note = "\nIMPORTANT: Return ONLY raw JSON with no markdown.\n" if strict_retry else ""
        return f"""Create an exam practice set using ONLY the study notes below.
Never use outside facts not in the notes.
Create exactly 3 short-answer questions (type "short") and 2 long-answer questions (type "long").
{retry_note}
Return ONLY valid JSON as an array of 5 objects:
[
  {{
    "type": "short",
    "question": "Short-answer question based on the notes?"
  }},
  {{
    "type": "long",
    "question": "Long-answer explanation question based on the notes?"
  }}
]

Study Notes:
{material}
"""

    questions = _run_gemini_prompt(build_prompt, parser=_parse_exam_questions_json, json_mode=True)
    return jsonify({"subject": safe_subject, "questions": questions, "truncated": truncated})


@app.route("/api/exam/grade", methods=["POST"])
def api_exam_grade():
    """Grade a student's typed exam answer out of 10 using ONLY the study notes."""
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", ""))
    note_title = data.get("title")
    question = str(data.get("question", "")).strip()
    user_answer = str(data.get("answer", "")).strip()

    if not question:
        raise StudyBuddyError("Exam question is required.", status_code=400)
    if not user_answer:
        raise StudyBuddyError("Please type an answer before grading.", status_code=400)

    safe_subject, material, truncated = _load_study_material(subject, note_title)

    def build_prompt(strict_retry: bool) -> str:
        retry_note = "\nIMPORTANT: Return ONLY raw JSON with no markdown.\n" if strict_retry else ""
        return f"""Grade the student's exam answer using ONLY the study notes below.
Never use outside knowledge when grading or writing the model answer.
{retry_note}
Question:
{question}

Student Answer:
{user_answer}

Return ONLY valid JSON:
{{
  "score": 8,
  "feedback": "Clear, encouraging feedback explaining what was right and what was missing according to the notes.",
  "model_answer": "A complete model answer written strictly from the notes."
}}
Score must be a number from 0 to 10.

Study Notes:
{material}
"""

    graded = _run_gemini_prompt(build_prompt, parser=_parse_exam_grade_json, json_mode=True)
    notes_core.record_activity()
    return jsonify({"subject": safe_subject, "truncated": truncated, **graded})


@app.route("/api/quiz/wrong-answer", methods=["POST"])
def api_save_wrong_answer():
    """Save a wrongly answered quiz question into wrong_answers.json."""
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", ""))
    question = str(data.get("question", ""))
    correct_answer = str(data.get("correct_answer", ""))
    explanation = str(data.get("explanation", ""))

    entry = notes_core.save_wrong_answer(subject, question, correct_answer, explanation)
    return jsonify({"message": "Wrong answer saved.", "entry": entry}), 201


@app.route("/api/revision", methods=["POST"])
def api_generate_revision():
    """Build a targeted weak-topic revision sheet from wrong answers + notes."""
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", ""))
    safe_subject, material, truncated = _load_study_material(subject)
    wrong_answers = notes_core.get_wrong_answers(safe_subject)

    if wrong_answers:
        wrong_lines = [
            f"- Question: {w['question']} | Correct Answer: {w['correct_answer']} | Explanation: {w['explanation']}"
            for w in wrong_answers[-15:]
        ]
        wrong_block = "\n".join(wrong_lines)
    else:
        wrong_block = "No saved wrong answers yet for this subject; focus on the core concepts in the notes."

    def build_prompt(strict_retry: bool) -> str:
        retry_note = "\nIMPORTANT: Return ONLY raw JSON with no markdown.\n" if strict_retry else ""
        return f"""Create a focused weak-topic revision sheet using ONLY the study notes and missed questions below.
Never include facts that are not in the notes.
{retry_note}
Saved Wrong Quiz Answers for {safe_subject}:
{wrong_block}

Return ONLY valid JSON:
{{
  "topics_to_revise": ["Topic 1", "Topic 2"],
  "explanations": [
    {{
      "topic": "Topic 1",
      "explanation": "Short clear explanation strictly from the notes."
    }}
  ],
  "practice_questions": [
    {{
      "question": "Quick practice question 1?",
      "answer": "Short answer from the notes."
    }},
    {{
      "question": "Quick practice question 2?",
      "answer": "Short answer from the notes."
    }},
    {{
      "question": "Quick practice question 3?",
      "answer": "Short answer from the notes."
    }}
  ]
}}

Study Notes:
{material}
"""

    sheet = _run_gemini_prompt(build_prompt, parser=_parse_revision_json, json_mode=True)
    return jsonify({"subject": safe_subject, "truncated": truncated, **sheet})


@app.route("/api/quiz/result", methods=["POST"])
def api_save_quiz_result():
    """Save a completed quiz score to results.json using the shared notes_core logic."""
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", ""))
    score = data.get("score")
    total = data.get("total")

    message = notes_core.save_quiz_result(subject, score, total)
    notes_core.record_activity()
    return jsonify({"message": message}), 201


@app.route("/api/progress", methods=["GET"])
def api_get_progress():
    """Return overall progress stats, per-subject averages, weak subjects, recent history, and streak."""
    summary = notes_core.get_progress_summary()
    summary["streak"] = notes_core.get_streak_summary()
    return jsonify(summary)


@app.route("/api/streak", methods=["GET"])
def api_get_streak():
    """Return current streak, longest streak, and 7-day activity dots."""
    return jsonify(notes_core.get_streak_summary())


@app.route("/api/planner", methods=["GET"])
def api_get_planner():
    """Return the saved study plan from planner.json if one exists."""
    return jsonify({"plan": notes_core.get_study_plan()})


@app.route("/api/planner", methods=["POST"])
def api_create_planner():
    """Build and save a day-by-day study plan (prioritizing weak subjects <60%)."""
    data = request.get_json(silent=True) or {}
    exam_date = str(data.get("exam_date", ""))
    subjects = data.get("subjects", "")
    try:
        hours_per_day = float(data.get("hours_per_day", 2))
    except (TypeError, ValueError) as exc:
        raise StudyBuddyError("Hours per day must be a valid number.", status_code=400) from exc

    plan = notes_core.build_study_plan(exam_date, subjects, hours_per_day)
    return jsonify({"plan": plan}), 201


@app.route("/api/planner/toggle", methods=["POST"])
def api_toggle_planner_task():
    """Toggle a study plan checkbox and persist the updated state in planner.json."""
    data = request.get_json(silent=True) or {}
    task_id = str(data.get("task_id", "")).strip()
    done = bool(data.get("done", False))
    plan = notes_core.toggle_planner_task(task_id, done)
    return jsonify({"plan": plan})


# Run the Flask development server when executing `python app.py`.
if __name__ == "__main__":
    app.run(debug=True, port=5000)
