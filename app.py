# Standard library imports for JSON parsing, file paths, regex, timing, auth, and environment variables.
import asyncio
import json
import os
import re
import secrets
import sys
import time
import traceback
from collections.abc import Callable
from datetime import datetime
from functools import wraps
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

# Import Authlib OAuth client for Google Sign-In (OpenID Connect).
from authlib.integrations.flask_client import OAuth
# Import load_dotenv to read environment variables (like GEMINI_API_KEY) from .env.
from dotenv import load_dotenv
# Import Flask tools to build the web server, render HTML, and return JSON responses.
from flask import Flask, g, jsonify, redirect, render_template, request, session, url_for
# Import the official Google GenAI SDK to call Gemini.
from google import genai
from google.genai import types

# Import database, MCP client bridge, and shared notes helper modules.
import db
import mcp_client
import notes_core
from mcp_client import MCPClientError, MCPToolError
from notes_core import StudyBuddyError

# Load variables from .env if the file exists.
load_dotenv(override=True)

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
# Default local HTTP port when running `python app.py`.
APP_PORT = 5000
# Maximum Gemini <-> MCP tool-calling rounds per request.
MAX_MCP_TOOL_ROUNDS = 6
# Strict read-only MCP tool allowlist exposed to Gemini for Quiz and Ask-Notes Chat.
MCP_READ_TOOLS_ALLOWLIST = frozenset(
    {"list_subjects", "list_notes", "get_note", "search_notes", "get_quiz_material"}
)


def _is_mcp_enabled() -> bool:
    """Return True when USE_MCP is enabled (default '1')."""
    load_dotenv(override=True)
    raw = os.getenv("USE_MCP", "1").strip().lower()
    return raw not in {"0", "false", "no", "off"}

_PLACEHOLDER_VALUES = {
    "",
    "your_key_here",
    "your_google_client_id_here",
    "your_google_client_secret_here",
    "your_random_secret_key_here",
    "change_me",
    "replace_me",
    "placeholder",
}


def _is_missing_env_value(value: str) -> bool:
    """Return True when an environment setting is empty or still set to a placeholder."""
    cleaned = value.strip()
    lower = cleaned.lower()
    return lower in _PLACEHOLDER_VALUES or lower.startswith("your_")


def _get_auth_config_status() -> tuple[bool, list[str], str, str]:
    """Inspect Google OAuth and Flask session env vars without crashing when missing."""
    load_dotenv(override=True)
    client_id = os.getenv("GOOGLE_CLIENT_ID", "").strip()
    client_secret = os.getenv("GOOGLE_CLIENT_SECRET", "").strip()
    secret_key = os.getenv("SECRET_KEY", "").strip()

    missing: list[str] = []
    if _is_missing_env_value(client_id):
        missing.append("GOOGLE_CLIENT_ID")
    if _is_missing_env_value(client_secret):
        missing.append("GOOGLE_CLIENT_SECRET")
    if _is_missing_env_value(secret_key):
        missing.append("SECRET_KEY")

    return (len(missing) == 0, missing, client_id, client_secret)


# Create the Flask web application.
app = Flask(__name__)
# Limit uploaded files so huge files cannot crash the server.
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024

_env_secret_key = os.getenv("SECRET_KEY", "").strip()
app.secret_key = (
    _env_secret_key
    if not _is_missing_env_value(_env_secret_key)
    else secrets.token_hex(32)
)
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("SESSION_COOKIE_SECURE", "0") == "1",
)

# Initialize SQLite tables on startup cleanly.
db.init_db()


def _log_gemini_key_status() -> None:
    """Log whether GEMINI_API_KEY is configured, its length, and its first 4 characters (never the full key)."""
    raw_key = os.getenv("GEMINI_API_KEY", "").strip()
    is_set = bool(raw_key) and not _is_missing_env_value(raw_key)
    prefix = raw_key[:4] if len(raw_key) > 4 else ""
    print(
        f"[Startup] GEMINI_API_KEY set={is_set} length={len(raw_key)} prefix={prefix!r}",
        flush=True,
    )


_log_gemini_key_status()

# Configure Authlib OAuth 2.0 / OIDC for Google sign-in.
oauth = OAuth(app)
google_oauth = oauth.register(
    name="google",
    client_id=os.getenv("GOOGLE_CLIENT_ID", "").strip() or None,
    client_secret=os.getenv("GOOGLE_CLIENT_SECRET", "").strip() or None,
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={"scope": "openid email profile"},
)


def _get_first_name(user: dict[str, Any] | None) -> str:
    """Extract the user's first name safely for UI greetings and prompts."""
    if not user:
        return ""
    raw_name = str(user.get("name") or "").strip()
    if raw_name:
        return raw_name.split()[0]
    email = str(user.get("email") or "").strip()
    return email.split("@")[0] if "@" in email else "Student"


def _time_based_greeting() -> str:
    """Return Good morning, Good afternoon, or Good evening for the current hour."""
    hour = datetime.now().hour
    if hour < 12:
        return "Good morning"
    if hour < 17:
        return "Good afternoon"
    return "Good evening"


def _student_address_line(user: dict[str, Any] | None) -> str:
    """Return a concise prompt instruction with the student's first name."""
    first_name = _get_first_name(user)
    if not first_name:
        return ""
    return f"The student's first name is {first_name}. Address them warmly as {first_name} when natural.\n"


def _sanitize_next_url(raw_next: str | None) -> str:
    """Validate redirect targets to allow only safe same-site relative paths."""
    if not raw_next:
        return "/"
    candidate = str(raw_next).strip()
    if not candidate or any(ch in candidate for ch in ("\\", "\r", "\n", "\x00")):
        return "/"
    if candidate.startswith("#"):
        candidate = f"/{candidate}"
    if candidate.startswith("//"):
        return "/"
    parsed = urlsplit(candidate)
    if parsed.scheme or parsed.netloc:
        return "/"
    if not parsed.path.startswith("/"):
        return "/"
    if parsed.path.startswith("/login") or parsed.path.startswith("/auth/"):
        return "/"
    rebuilt = parsed.path
    if parsed.query:
        rebuilt += f"?{parsed.query}"
    if parsed.fragment:
        rebuilt += f"#{parsed.fragment}"
    return rebuilt


def _current_redirect_uri() -> str:
    """Build http://localhost:<port>/auth/callback matching the running server port."""
    host = request.host or f"localhost:{APP_PORT}"
    port = APP_PORT
    if ":" in host:
        maybe_port = host.rsplit(":", 1)[1].strip()
        if maybe_port.isdigit():
            port = int(maybe_port)
    return f"http://localhost:{port}/auth/callback"


@app.before_request
def load_logged_in_user() -> None:
    """Load the signed-in user record from SQLite into g.current_user for this request."""
    g.current_user = None
    user_id = session.get("user_id")
    if isinstance(user_id, int):
        user = db.get_user_by_id(user_id)
        if user:
            g.current_user = user
        else:
            session.pop("user_id", None)


def login_required_api(view_func):
    """Require an authenticated session on API endpoints, returning HTTP 401 JSON when signed out."""
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if g.current_user is None:
            return jsonify({"error": "Authentication required. Please sign in with Google."}), 401
        return view_func(*args, **kwargs)
    return wrapped


def login_required_page(view_func):
    """Require an authenticated session on protected pages, redirecting to /login?next=..."""
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if g.current_user is None:
            next_target = _sanitize_next_url(request.full_path.rstrip("?"))
            return redirect(url_for("login_page", next=next_target))
        return view_func(*args, **kwargs)
    return wrapped


def _create_gemini_client() -> genai.Client:
    """Create a Gemini API client using GEMINI_API_KEY from .env."""
    # Re-load .env in case the user updated the key while the app was running.
    load_dotenv(override=True)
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


def _call_gemini_response_with_retries(
    client: genai.Client,
    model_name: str,
    contents: Any,
    config: types.GenerateContentConfig | None = None,
) -> Any:
    """Call Gemini generate_content and retry up to 3 times on 503 or 429 errors."""
    for retry_index in range(len(GEMINI_RETRY_DELAYS) + 1):
        try:
            return client.models.generate_content(
                model=model_name,
                contents=contents,
                config=config,
            )
        except Exception as exc:
            is_last_try = retry_index >= len(GEMINI_RETRY_DELAYS)
            if not _is_retryable_gemini_error(exc) or is_last_try:
                raise

            wait_seconds = GEMINI_RETRY_DELAYS[retry_index]
            time.sleep(wait_seconds)

    raise RuntimeError("Gemini retries exhausted.")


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
    response = _call_gemini_response_with_retries(client, model_name, prompt, config=config)
    return response.text or ""


def _strip_code_fences(raw_text: str) -> str:
    """Remove ```json ... ``` markdown code fences if Gemini wraps its response in them."""
    cleaned = raw_text.strip()
    match = re.match(r"^```(?:json)?\s*(.*?)\s*```$", cleaned, flags=re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return cleaned


def _load_study_material(
    subject: str, title: str | None = None, user_id: int | None = None
) -> tuple[str, str, bool]:
    """Load note text for a subject (or single note) and limit it to MAX_NOTE_CHARS."""
    raw_notes = notes_core.get_notes_for_quiz(subject, title, user_id=user_id)
    if not raw_notes.strip():
        raise StudyBuddyError("The selected notes are empty.", status_code=400)
    truncated = len(raw_notes) > MAX_NOTE_CHARS
    safe_subject = notes_core.sanitize_name(subject, "Subject")
    return safe_subject, raw_notes[:MAX_NOTE_CHARS], truncated


def _mask_api_key(text: str) -> str:
    """Ensure no literal GEMINI_API_KEY string appears in logs."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if api_key and len(api_key) > 4 and api_key in text:
        return text.replace(api_key, f"{api_key[:4]}...[REDACTED]")
    return text


def _extract_exception_status(exc: Exception) -> int | None:
    """Read an HTTP status code from a Gemini SDK or HTTP exception if present."""
    for attr in ("code", "status_code"):
        val = getattr(exc, attr, None)
        if isinstance(val, int):
            return val
    return None


def _map_gemini_error(exc: Exception) -> tuple[str, int]:
    """Return a clean user-facing UI message and HTTP status code without exposing raw errors."""
    status_code = _extract_exception_status(exc)
    text_upper = str(exc).upper()

    if (
        status_code in (400, 401)
        or "API_KEY_INVALID" in text_upper
        or "API KEY NOT VALID" in text_upper
    ):
        return (
            "The API key looks wrong. Check your .env file.",
            status_code if status_code in (400, 401) else 400,
        )

    if status_code == 403 or "PERMISSION_DENIED" in text_upper or "403" in text_upper:
        return (
            "This Google project can't use the Gemini API right now.",
            403,
        )

    if (
        status_code == 429
        or "RESOURCE_EXHAUSTED" in text_upper
        or "429" in text_upper
        or "QUOTA" in text_upper
    ):
        return (
            "Usage limit reached. Try again in a minute.",
            429,
        )

    return (
        "Gemini is busy. Please try again in a minute.",
        503,
    )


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
    api_failures: list[tuple[str, Exception]] = []

    for model_name in (GEMINI_MODEL, GEMINI_FALLBACK_MODEL):
        attempts = 2 if (json_mode and parser is not None) else 1
        for attempt in range(attempts):
            prompt = prompt_builder(attempt == 1)
            try:
                raw_response = _call_gemini_with_retries(
                    client, model_name, prompt, json_mode=json_mode
                )
            except Exception as exc:
                api_failures.append((model_name, exc))
                break

            if parser is None:
                text = raw_response.strip()
                if not text:
                    api_failures.append((model_name, RuntimeError("Empty response from Gemini.")))
                    break
                return text

            try:
                cleaned = _strip_code_fences(raw_response) if json_mode else raw_response
                return parser(cleaned)
            except (ValueError, json.JSONDecodeError) as exc:
                last_json_error = exc

    if api_failures or last_json_error is None:
        if api_failures:
            for failed_model, failed_exc in api_failures:
                err_status = _extract_exception_status(failed_exc)
                err_msg = _mask_api_key(str(failed_exc))
                print(
                    f"[Gemini API Error] model={failed_model} "
                    f"type={type(failed_exc).__name__} "
                    f"status_code={err_status!r} "
                    f"message={err_msg}",
                    flush=True,
                )
            _, last_exc = api_failures[-1]
            try:
                raise last_exc
            except Exception as exc:
                traceback.print_exc()
                ui_message, ui_status = _map_gemini_error(exc)
                raise StudyBuddyError(ui_message, status_code=ui_status) from exc

        raise StudyBuddyError(
            "Gemini is busy. Please try again in a minute.",
            status_code=503,
        )

    raise StudyBuddyError(
        f"Gemini returned invalid data after retrying ({last_json_error}). Please try again.",
        status_code=502,
    )


def _sanitize_schema_for_gemini(schema: Any) -> Any:
    """Normalize MCP JSON Schema (e.g. Pydantic anyOf nullable types) for Gemini FunctionDeclaration."""
    if not isinstance(schema, dict):
        return schema

    if "anyOf" in schema and isinstance(schema["anyOf"], list):
        non_null = [
            item
            for item in schema["anyOf"]
            if not (isinstance(item, dict) and item.get("type") == "null")
        ]
        if len(non_null) == 1 and isinstance(non_null[0], dict):
            merged = {k: v for k, v in schema.items() if k != "anyOf"}
            merged.update(non_null[0])
            schema = merged

    cleaned: dict[str, Any] = {}
    for key, value in schema.items():
        if key in {"title", "default", "additionalProperties"}:
            continue
        if key == "properties" and isinstance(value, dict):
            cleaned[key] = {
                prop_name: _sanitize_schema_for_gemini(prop_schema)
                for prop_name, prop_schema in value.items()
            }
        elif key == "items":
            cleaned[key] = _sanitize_schema_for_gemini(value)
        else:
            cleaned[key] = value

    if "type" not in cleaned and "properties" in cleaned:
        cleaned["type"] = "object"
    return cleaned


def _build_gemini_tools_from_mcp(
    mcp_tools: list[dict[str, Any]], allowlist: frozenset[str]
) -> list[types.Tool]:
    """Convert allowlisted MCP server tool specs into Gemini FunctionDeclarations."""
    declarations: list[types.FunctionDeclaration] = []
    for tool in mcp_tools:
        name = str(tool.get("name", ""))
        if name not in allowlist:
            continue
        schema = _sanitize_schema_for_gemini(
            tool.get("input_schema") or {"type": "object", "properties": {}}
        )
        declarations.append(
            types.FunctionDeclaration(
                name=name,
                description=str(tool.get("description", "")),
                parameters_json_schema=schema,
            )
        )
    if not declarations:
        raise MCPClientError("No allowlisted MCP tools were exposed by the server.")
    return [types.Tool(function_declarations=declarations)]


def _format_tool_call_label(tool_name: str, args: dict[str, Any]) -> str:
    """Format a compact human-readable label like get_quiz_material(\"Maths\") for UI display."""
    if not args:
        return f"{tool_name}()"
    ordered = []
    for key in ("subject", "title", "topic", "keyword"):
        if key in args and args[key] not in (None, ""):
            ordered.append(json.dumps(str(args[key])))
    for key, val in args.items():
        if key not in {"subject", "title", "topic", "keyword"} and val not in (None, ""):
            ordered.append(json.dumps(str(val)))
    return f"{tool_name}({', '.join(ordered)})"


def _run_gemini_with_mcp(
    user_id: int,
    system_instruction: str,
    user_prompt: str,
    allowlist: frozenset[str],
    parser: Callable[[str], Any] | None = None,
    json_schema_reminder: str = "",
) -> tuple[Any, list[str], bool]:
    """Run Gemini with allowlisted MCP tools via server.py, returning (result, tools_used, truncated)."""
    client = _create_gemini_client()

    async def _session_runner(mcp: mcp_client.MCPToolSession) -> tuple[Any, list[str], bool]:
        mcp_tools = await mcp.list_tools()
        gemini_tools = _build_gemini_tools_from_mcp(mcp_tools, allowlist)
        api_failures: list[tuple[str, Exception]] = []
        last_json_error: Exception | None = None

        for model_name in (GEMINI_MODEL, GEMINI_FALLBACK_MODEL):
            contents: list[Any] = [user_prompt]
            tools_used: list[str] = []
            truncated = False
            last_tool_error: str | None = None

            try:
                final_text = ""
                for round_idx in range(MAX_MCP_TOOL_ROUNDS):
                    # Round 0 requires at least one MCP tool call so notes always come from MCP.
                    mode = (
                        types.FunctionCallingConfigMode.ANY
                        if round_idx == 0
                        else types.FunctionCallingConfigMode.AUTO
                    )
                    config = types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        tools=gemini_tools,
                        tool_config=types.ToolConfig(
                            function_calling_config=types.FunctionCallingConfig(mode=mode)
                        ),
                    )
                    response = await asyncio.to_thread(
                        _call_gemini_response_with_retries,
                        client,
                        model_name,
                        contents,
                        config,
                    )

                    function_calls = list(getattr(response, "function_calls", None) or [])
                    if not function_calls:
                        final_text = (getattr(response, "text", None) or "").strip()
                        break

                    # Preserve the model's function-call turn in conversation contents.
                    candidates = getattr(response, "candidates", None) or []
                    if candidates and getattr(candidates[0], "content", None) is not None:
                        contents.append(candidates[0].content)

                    response_parts: list[types.Part] = []
                    for fc in function_calls:
                        fc_name = str(getattr(fc, "name", "") or "")
                        fc_args = dict(getattr(fc, "args", None) or {})
                        fc_id = getattr(fc, "id", None)

                        if fc_name not in allowlist:
                            tool_payload: dict[str, Any] = {
                                "error": f"Tool '{fc_name}' is not permitted for this action."
                            }
                        else:
                            tools_used.append(_format_tool_call_label(fc_name, fc_args))
                            try:
                                raw_result = await mcp.call_tool(fc_name, fc_args)
                                serialized = (
                                    raw_result
                                    if isinstance(raw_result, str)
                                    else json.dumps(raw_result, ensure_ascii=False)
                                )
                                if len(serialized) > MAX_NOTE_CHARS:
                                    serialized = serialized[:MAX_NOTE_CHARS]
                                    truncated = True
                                tool_payload = {"result": serialized}
                            except MCPToolError as tool_err:
                                last_tool_error = str(tool_err)
                                tool_payload = {"error": last_tool_error}

                        response_parts.append(
                            types.Part.from_function_response(
                                name=fc_name,
                                response=tool_payload,
                                id=fc_id,
                            )
                        )

                    contents.append(types.Content(role="user", parts=response_parts))

                # If tool rounds hit max without a final text message, prompt once cleanly without tools.
                if not final_text and tools_used:
                    wrap_up_config = types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        response_mime_type="application/json" if parser is not None else None,
                    )
                    wrap_prompt = (
                        json_schema_reminder
                        or "Using ONLY the notes returned by the MCP tools above, provide your final response now."
                    )
                    contents.append(wrap_prompt)
                    wrap_resp = await asyncio.to_thread(
                        _call_gemini_response_with_retries,
                        client,
                        model_name,
                        contents,
                        wrap_up_config,
                    )
                    final_text = (getattr(wrap_resp, "text", None) or "").strip()

                if parser is None:
                    if final_text:
                        return final_text, tools_used, truncated
                    raise ValueError("Empty response from Gemini.")

                try:
                    return parser(_strip_code_fences(final_text)), tools_used, truncated
                except (ValueError, json.JSONDecodeError) as parse_exc:
                    last_json_error = parse_exc
                    # One strict JSON repair pass if Gemini wrapped or explained its answer.
                    repair_config = types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        response_mime_type="application/json",
                    )
                    repair_contents = list(contents)
                    repair_contents.append(
                        f"Your previous answer was not valid JSON ({parse_exc}). "
                        f"Return ONLY raw JSON matching this structure:\n{json_schema_reminder}"
                    )
                    repair_resp = await asyncio.to_thread(
                        _call_gemini_response_with_retries,
                        client,
                        model_name,
                        repair_contents,
                        repair_config,
                    )
                    repair_text = (getattr(repair_resp, "text", None) or "").strip()
                    return parser(_strip_code_fences(repair_text)), tools_used, truncated

            except MCPClientError:
                raise
            except (ValueError, json.JSONDecodeError) as parse_exc:
                last_json_error = parse_exc
                if last_tool_error and (
                    "no notes" in last_tool_error.lower()
                    or "not found" in last_tool_error.lower()
                ):
                    raise StudyBuddyError(last_tool_error, status_code=404) from parse_exc
                continue
            except Exception as exc:
                api_failures.append((model_name, exc))
                continue

        if api_failures:
            for failed_model, failed_exc in api_failures:
                err_status = _extract_exception_status(failed_exc)
                print(
                    f"[Gemini API Error] model={failed_model} "
                    f"type={type(failed_exc).__name__} "
                    f"status_code={err_status!r} "
                    f"message={_mask_api_key(str(failed_exc))}",
                    flush=True,
                )
            _, last_exc = api_failures[-1]
            try:
                raise last_exc
            except Exception as exc:
                traceback.print_exc()
                ui_message, ui_status = _map_gemini_error(exc)
                raise StudyBuddyError(ui_message, status_code=ui_status) from exc

        raise StudyBuddyError(
            f"Gemini returned invalid data after retrying ({last_json_error}). Please try again.",
            status_code=502,
        )

    return mcp_client.run_mcp_session(user_id, _session_runner)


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


def _build_quiz_prompt(
    material: str,
    num_questions: int,
    difficulty: str,
    strict_retry: bool = False,
    student_first_name: str = "",
) -> str:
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
    personal_note = (
        f"Prepare this quiz for {student_first_name} using encouraging, clear explanations when needed.\n"
        if student_first_name
        else ""
    )

    return f"""Create {num_questions} multiple-choice quiz questions ONLY from the study notes below.
Never use outside facts or knowledge that are not in the notes.
Difficulty level: {difficulty_guides[difficulty]}.
{personal_note}{retry_note}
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
    """Serve the main single-page web interface with public landing and personalised user state."""
    user = g.current_user
    auth_configured, missing_env_vars, _, _ = _get_auth_config_status()
    first_name = _get_first_name(user)
    greeting = _time_based_greeting() if user else ""
    hero_stats = (
        notes_core.get_user_hero_stats(int(user["id"]))
        if user
        else {
            "note_count": None,
            "subject_count": None,
            "latest_subject": None,
            "total_quizzes": None,
            "overall_average": None,
            "current_streak": None,
        }
    )
    return render_template(
        "index.html",
        current_user=user,
        first_name=first_name,
        greeting=greeting,
        hero_stats=hero_stats,
        auth_configured=auth_configured,
        missing_env_vars=missing_env_vars,
        redirect_uri=_current_redirect_uri(),
    )


@app.route("/login", methods=["GET"])
def login_page():
    """Render the Google Sign-In page (or friendly setup guide when OAuth env vars are missing)."""
    next_url = _sanitize_next_url(request.args.get("next"))
    if g.current_user is not None:
        return redirect(next_url)

    auth_configured, missing_env_vars, _, _ = _get_auth_config_status()
    show_setup = (request.args.get("setup") == "1") or not auth_configured
    error_message = request.args.get("error", "").strip()
    return render_template(
        "login.html",
        next_url=next_url,
        auth_configured=auth_configured,
        show_setup=show_setup,
        missing_env_vars=missing_env_vars,
        redirect_uri=_current_redirect_uri(),
        error_message=error_message,
    )


@app.route("/auth/google", methods=["GET"])
def auth_google():
    """Start Google OAuth 2.0 / OpenID Connect sign-in, or show setup guidance if unconfigured."""
    next_url = _sanitize_next_url(request.args.get("next"))
    auth_configured, missing_env_vars, client_id, client_secret = _get_auth_config_status()
    if not auth_configured:
        return render_template(
            "login.html",
            next_url=next_url,
            auth_configured=False,
            show_setup=True,
            missing_env_vars=missing_env_vars,
            redirect_uri=_current_redirect_uri(),
            error_message="",
        )

    google_oauth.client_id = client_id
    google_oauth.client_secret = client_secret

    nonce = secrets.token_urlsafe(24)
    session["oauth_nonce"] = nonce
    session["oauth_next"] = next_url
    redirect_uri = _current_redirect_uri()
    return google_oauth.authorize_redirect(redirect_uri, nonce=nonce)


@app.route("/auth/callback", methods=["GET"])
def auth_callback():
    """Handle Google OIDC callback, verify ID token and nonce, and start user session."""
    next_url = _sanitize_next_url(session.pop("oauth_next", None))
    auth_configured, missing_env_vars, client_id, client_secret = _get_auth_config_status()
    if not auth_configured:
        return render_template(
            "login.html",
            next_url=next_url,
            auth_configured=False,
            show_setup=True,
            missing_env_vars=missing_env_vars,
            redirect_uri=_current_redirect_uri(),
            error_message="",
        )

    google_oauth.client_id = client_id
    google_oauth.client_secret = client_secret
    nonce = session.pop("oauth_nonce", None)

    try:
        token = google_oauth.authorize_access_token()
        claims = google_oauth.parse_id_token(token, nonce=nonce)
    except Exception:
        return redirect(
            url_for(
                "login_page",
                next=next_url,
                error="Google sign-in could not be completed. Please try again.",
            )
        )

    if not claims or not claims.get("sub") or not claims.get("email"):
        return redirect(
            url_for(
                "login_page",
                next=next_url,
                error="Google account profile information was incomplete.",
            )
        )

    user = db.upsert_google_user(
        google_sub=str(claims["sub"]),
        email=str(claims["email"]),
        name=str(claims.get("name") or ""),
        picture=str(claims.get("picture") or ""),
    )
    session["user_id"] = int(user["id"])
    return redirect(next_url)


@app.route("/logout", methods=["POST"])
def logout():
    """Clear the user's session cookie and return to the public home page."""
    session.clear()
    return redirect(url_for("index"))


@app.route("/my-notes", methods=["GET"])
@app.route("/quiz-mode", methods=["GET"])
@app.route("/study-tools", methods=["GET"])
@app.route("/ask-notes", methods=["GET"])
@app.route("/planner", methods=["GET"])
@app.route("/progress", methods=["GET"])
@login_required_page
def protected_section_redirect():
    """Protected deep links for each section: redirect signed-out visitors to /login?next=..."""
    section = request.path.strip("/")
    return redirect(f"/#{section}")


@app.route("/api/notes", methods=["GET"])
@login_required_api
def api_list_notes():
    """Return all saved notes for the signed-in user grouped by subject as JSON."""
    grouped_notes = notes_core.list_all_notes_grouped(user_id=int(g.current_user["id"]))
    return jsonify({"notes": grouped_notes})


@app.route("/api/upload", methods=["POST"])
@login_required_api
def api_upload_note():
    """Handle TXT, MD, or PDF note uploads for the signed-in user."""
    subject = request.form.get("subject", "").strip()
    uploaded_file = request.files.get("file")

    # Make sure a file was actually selected in the form.
    if uploaded_file is None or not uploaded_file.filename:
        raise StudyBuddyError("Please choose a TXT, MD, or PDF file to upload.", status_code=400)

    # If no subject was provided, use the uploaded file's name (without extension) as the subject.
    if not subject:
        subject = Path(uploaded_file.filename).stem

    # Read the raw bytes from the uploaded file and save under uploads/<user_id>/<subject>/.
    file_bytes = uploaded_file.read()
    result = notes_core.save_uploaded_file(
        subject, uploaded_file.filename, file_bytes, user_id=int(g.current_user["id"])
    )
    return jsonify(result), 201


@app.route("/api/notes/<subject>/<title>", methods=["DELETE"])
@login_required_api
def api_delete_note(subject: str, title: str):
    """Delete a specific note owned by the signed-in user and return a confirmation message."""
    message = notes_core.delete_note(subject, title, user_id=int(g.current_user["id"]))
    return jsonify({"message": message})


@app.route("/api/quiz/generate", methods=["POST"])
@login_required_api
def api_generate_quiz():
    """Generate multiple-choice quiz questions from the signed-in user's saved notes."""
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

    user_id = int(g.current_user["id"])
    first_name = _get_first_name(g.current_user)
    safe_subject = notes_core.sanitize_name(subject, "Subject")
    clean_title = note_title.strip() if isinstance(note_title, str) and note_title.strip() else ""

    used_mcp = False
    tools_used: list[str] = []
    truncated = False
    questions: list[dict[str, Any]] | None = None

    if _is_mcp_enabled():
        try:
            system_instruction = (
                "You are StudyBuddy AI's quiz generator. "
                "You MUST retrieve the student's study notes ONLY by calling the provided MCP tools "
                "(`get_quiz_material`, `get_note`, `list_notes`, `list_subjects`, `search_notes`). "
                "Build every question strictly from the notes returned by those tools, NEVER from outside knowledge. "
                "If the selected subject or note has no notes, explain clearly that no notes were found."
            )
            target_line = (
                f"Read the specific note `{clean_title}` inside subject `{safe_subject}` using `get_note`."
                if clean_title
                else f"Fetch the notes for subject `{safe_subject}` using `get_quiz_material` (subject={json.dumps(safe_subject)})."
            )
            schema_example = f"""[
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
]"""
            personal_line = (
                f"Address {first_name} warmly in explanations when natural.\n"
                if first_name
                else ""
            )
            user_prompt = (
                f"Generate {num_questions} multiple-choice quiz questions at `{difficulty}` difficulty "
                f"for subject `{safe_subject}`.\n"
                f"{target_line}\n"
                f"{personal_line}"
                f"Return ONLY valid JSON (an array of {num_questions} objects) using this exact structure:\n"
                f"{schema_example}"
            )
            questions, tools_used, truncated = _run_gemini_with_mcp(
                user_id=user_id,
                system_instruction=system_instruction,
                user_prompt=user_prompt,
                allowlist=MCP_READ_TOOLS_ALLOWLIST,
                parser=_parse_quiz_json,
                json_schema_reminder=schema_example,
            )
            used_mcp = True
        except MCPClientError as mcp_err:
            print(
                f"[MCP Fallback] Quiz generation falling back to direct notes_core: {mcp_err}",
                file=sys.stderr,
                flush=True,
            )

    if questions is None:
        safe_subject, material, truncated = _load_study_material(
            subject, note_title, user_id=user_id
        )
        try:
            questions = _run_gemini_prompt(
                prompt_builder=lambda strict: _build_quiz_prompt(
                    material=material,
                    num_questions=num_questions,
                    difficulty=difficulty,
                    strict_retry=strict,
                    student_first_name=first_name,
                ),
                parser=_parse_quiz_json,
                json_mode=True,
            )
        except StudyBuddyError:
            raise
        except Exception as exc:
            err_status = _extract_exception_status(exc)
            print(
                f"[Quiz Generate Error] type={type(exc).__name__} "
                f"status_code={err_status!r} message={_mask_api_key(str(exc))}",
                flush=True,
            )
            traceback.print_exc()
            ui_message, ui_status = _map_gemini_error(exc)
            return jsonify({"error": ui_message}), ui_status

    return jsonify(
        {
            "subject": safe_subject,
            "questions": questions,
            "truncated": truncated,
            "used_mcp": used_mcp,
            "mcp_tools_used": tools_used,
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
@login_required_api
def api_generate_summary():
    """Generate a study overview and 5-8 key points ONLY from the selected notes."""
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", ""))
    note_title = data.get("title")
    user_id = int(g.current_user["id"])
    student_note = _student_address_line(g.current_user)
    safe_subject, material, truncated = _load_study_material(subject, note_title, user_id=user_id)

    def build_prompt(strict_retry: bool) -> str:
        retry_note = "\nIMPORTANT: Return ONLY raw JSON with no markdown.\n" if strict_retry else ""
        return f"""Summarize the study notes below using ONLY the provided notes.
Never add outside facts or information not written in the notes.
{student_note}{retry_note}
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
    notes_core.record_activity(user_id=user_id)
    return jsonify({"subject": safe_subject, "truncated": truncated, **summary})


@app.route("/api/glossary", methods=["POST"])
@login_required_api
def api_generate_glossary():
    """Generate a key terms glossary ({term, definition}) ONLY from the selected notes."""
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", ""))
    note_title = data.get("title")
    user_id = int(g.current_user["id"])
    student_note = _student_address_line(g.current_user)
    safe_subject, material, truncated = _load_study_material(subject, note_title, user_id=user_id)

    def build_prompt(strict_retry: bool) -> str:
        retry_note = "\nIMPORTANT: Return ONLY raw JSON with no markdown.\n" if strict_retry else ""
        return f"""Extract important key terms and their definitions using ONLY the study notes below.
Never use outside knowledge.
{student_note}{retry_note}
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
@login_required_api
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

    user_id = int(g.current_user["id"])
    student_note = _student_address_line(g.current_user)
    safe_subject, material, truncated = _load_study_material(subject, note_title, user_id=user_id)

    def build_prompt(strict_retry: bool) -> str:
        retry_note = "\nIMPORTANT: Return ONLY raw JSON with no markdown.\n" if strict_retry else ""
        return f"""Create {count} study flashcards using ONLY the study notes below.
Never include facts that are not in the notes.
{student_note}{retry_note}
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
    notes_core.record_activity(user_id=user_id)
    return jsonify({"subject": safe_subject, "cards": cards, "truncated": truncated})


@app.route("/api/chat", methods=["POST"])
@login_required_api
def api_ask_notes_chat():
    """Answer a student's chat question using ONLY the selected subject's notes."""
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", ""))
    question = str(data.get("question", "")).strip()
    raw_history = data.get("history") or []

    if not question:
        raise StudyBuddyError("Please enter a question to ask your notes.", status_code=400)

    user_id = int(g.current_user["id"])
    student_note = _student_address_line(g.current_user)
    safe_subject = notes_core.sanitize_name(subject, "Subject")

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

    used_mcp = False
    tools_used: list[str] = []
    truncated = False
    answer: str | None = None

    if _is_mcp_enabled():
        try:
            system_instruction = (
                "You are a helpful study tutor. Answer the student's question using ONLY the study notes "
                "retrieved via the provided MCP tools (`get_quiz_material`, `get_note`, `list_notes`, "
                "`search_notes`, `list_subjects`). Never use outside facts or knowledge not present in the notes. "
                f"{student_note}"
                "If the subject has no notes or the answer is not in the notes, reply with this exact sentence:\n"
                '"I couldn\'t find that in your notes."'
            )
            user_prompt = (
                f"Selected Subject: {safe_subject}\n\n"
                f"Recent Conversation:\n{history_block}\n\n"
                f"Student's New Question:\n{question}\n\n"
                f"Call `get_quiz_material` for `{safe_subject}` (or search/get the relevant note) first, then answer."
            )
            answer, tools_used, truncated = _run_gemini_with_mcp(
                user_id=user_id,
                system_instruction=system_instruction,
                user_prompt=user_prompt,
                allowlist=MCP_READ_TOOLS_ALLOWLIST,
                parser=None,
            )
            used_mcp = True
        except MCPClientError as mcp_err:
            print(
                f"[MCP Fallback] Ask-Notes chat falling back to direct notes_core: {mcp_err}",
                file=sys.stderr,
                flush=True,
            )

    if answer is None:
        safe_subject, material, truncated = _load_study_material(subject, user_id=user_id)

        def build_prompt(_strict_retry: bool) -> str:
            return f"""You are a helpful study tutor. Answer the student's question using ONLY the study notes below.
Never use outside facts or knowledge not present in the notes.
{student_note}If the answer is not in the notes, reply with this exact sentence:
"I couldn't find that in your notes."

Recent Conversation:
{history_block}

Student's New Question:
{question}

Study Notes:
{material}
"""

        answer = _run_gemini_prompt(build_prompt, parser=None, json_mode=False)

    notes_core.record_activity(user_id=user_id)
    return jsonify(
        {
            "subject": safe_subject,
            "answer": answer,
            "truncated": truncated,
            "used_mcp": used_mcp,
            "mcp_tools_used": tools_used,
        }
    )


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
@login_required_api
def api_exam_generate():
    """Generate 3 short-answer and 2 long-answer exam questions ONLY from the notes."""
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", ""))
    note_title = data.get("title")
    user_id = int(g.current_user["id"])
    student_note = _student_address_line(g.current_user)
    safe_subject, material, truncated = _load_study_material(subject, note_title, user_id=user_id)

    def build_prompt(strict_retry: bool) -> str:
        retry_note = "\nIMPORTANT: Return ONLY raw JSON with no markdown.\n" if strict_retry else ""
        return f"""Create an exam practice set using ONLY the study notes below.
Never use outside facts not in the notes.
Create exactly 3 short-answer questions (type "short") and 2 long-answer questions (type "long").
{student_note}{retry_note}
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
@login_required_api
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

    user_id = int(g.current_user["id"])
    student_note = _student_address_line(g.current_user)
    safe_subject, material, truncated = _load_study_material(subject, note_title, user_id=user_id)

    def build_prompt(strict_retry: bool) -> str:
        retry_note = "\nIMPORTANT: Return ONLY raw JSON with no markdown.\n" if strict_retry else ""
        return f"""Grade the student's exam answer using ONLY the study notes below.
Never use outside knowledge when grading or writing the model answer.
{student_note}{retry_note}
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
    notes_core.record_activity(user_id=user_id)
    return jsonify({"subject": safe_subject, "truncated": truncated, **graded})


@app.route("/api/quiz/wrong-answer", methods=["POST"])
@login_required_api
def api_save_wrong_answer():
    """Save a wrongly answered quiz question for the signed-in user."""
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", ""))
    question = str(data.get("question", ""))
    correct_answer = str(data.get("correct_answer", ""))
    explanation = str(data.get("explanation", ""))

    entry = notes_core.save_wrong_answer(
        subject, question, correct_answer, explanation, user_id=int(g.current_user["id"])
    )
    return jsonify({"message": "Wrong answer saved.", "entry": entry}), 201


@app.route("/api/revision", methods=["POST"])
@login_required_api
def api_generate_revision():
    """Build a targeted weak-topic revision sheet from the signed-in user's wrong answers and notes."""
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", ""))
    user_id = int(g.current_user["id"])
    student_note = _student_address_line(g.current_user)
    safe_subject, material, truncated = _load_study_material(subject, user_id=user_id)
    wrong_answers = notes_core.get_wrong_answers(safe_subject, user_id=user_id)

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
{student_note}{retry_note}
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
@login_required_api
def api_save_quiz_result():
    """Save a completed quiz score and inspect weak subjects through MCP when enabled."""
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", ""))
    score = data.get("score")
    total = data.get("total")
    user_id = int(g.current_user["id"])

    used_mcp = False
    message: str | None = None
    weak_summary: str | None = None

    if _is_mcp_enabled():
        try:
            async def _save_via_mcp(mcp: mcp_client.MCPToolSession) -> tuple[str, str]:
                save_msg = await mcp.call_tool(
                    "save_quiz_result",
                    {"subject": subject, "score": score, "total": total},
                )
                weak_msg = await mcp.call_tool("get_weak_subjects")
                return str(save_msg), str(weak_msg)

            message, weak_summary = mcp_client.run_mcp_session(user_id, _save_via_mcp)
            used_mcp = True
        except MCPToolError as tool_err:
            raise StudyBuddyError(str(tool_err), status_code=400) from tool_err
        except MCPClientError as mcp_err:
            print(
                f"[MCP Fallback] Saving quiz result falling back to direct notes_core: {mcp_err}",
                file=sys.stderr,
                flush=True,
            )

    if message is None:
        message = notes_core.save_quiz_result(subject, score, total, user_id=user_id)
        weak_summary = notes_core.get_weak_subjects(user_id=user_id)

    notes_core.record_activity(user_id=user_id)
    return jsonify(
        {
            "message": message,
            "weak_subjects_summary": weak_summary,
            "used_mcp": used_mcp,
        }
    ), 201


@app.route("/api/progress", methods=["GET"])
@login_required_api
def api_get_progress():
    """Return overall progress stats, per-subject averages, weak subjects, recent history, and streak."""
    user_id = int(g.current_user["id"])
    summary = notes_core.get_progress_summary(user_id=user_id)
    summary["streak"] = notes_core.get_streak_summary(user_id=user_id)
    return jsonify(summary)


@app.route("/api/streak", methods=["GET"])
@login_required_api
def api_get_streak():
    """Return current streak, longest streak, and 7-day activity dots for the signed-in user."""
    return jsonify(notes_core.get_streak_summary(user_id=int(g.current_user["id"])))


@app.route("/api/planner", methods=["GET"])
@login_required_api
def api_get_planner():
    """Return the saved study plan for the signed-in user if one exists."""
    return jsonify({"plan": notes_core.get_study_plan(user_id=int(g.current_user["id"]))})


@app.route("/api/planner", methods=["POST"])
@login_required_api
def api_create_planner():
    """Build and save a day-by-day study plan for the signed-in user."""
    data = request.get_json(silent=True) or {}
    exam_date = str(data.get("exam_date", ""))
    subjects = data.get("subjects", "")
    try:
        hours_per_day = float(data.get("hours_per_day", 2))
    except (TypeError, ValueError) as exc:
        raise StudyBuddyError("Hours per day must be a valid number.", status_code=400) from exc

    plan = notes_core.build_study_plan(
        exam_date, subjects, hours_per_day, user_id=int(g.current_user["id"])
    )
    return jsonify({"plan": plan}), 201


@app.route("/api/planner/toggle", methods=["POST"])
@login_required_api
def api_toggle_planner_task():
    """Toggle a study plan checkbox for the signed-in user."""
    data = request.get_json(silent=True) or {}
    task_id = str(data.get("task_id", "")).strip()
    done = bool(data.get("done", False))
    plan = notes_core.toggle_planner_task(task_id, done, user_id=int(g.current_user["id"]))
    return jsonify({"plan": plan})


# Run the Flask development server when executing `python app.py`.
if __name__ == "__main__":
    app.run(debug=True, port=APP_PORT)
