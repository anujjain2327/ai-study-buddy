# AI Personal Study Buddy

**Local MCP Notes + Gemini Quiz Tutor** — a Flask web application, Google OAuth workspace, per-user SQLite store, and stdio MCP server that keeps your notes, AI quizzes, flashcards, tutor chat, and study progress unified across both the website and MCP tools.

## Project Structure

- `app.py` — Flask web backend, Google OAuth 2.0 / OIDC login, per-user API routes, and Gemini + MCP function-calling integration
- `mcp_client.py` — Stdio MCP client bridge that runs `server.py` with a minimal environment and bridges async MCP calls for Flask
- `server.py` — MCP server (`MCPServer` in `mcp` 2.x) exposing note, quiz, progress, and weak-subject tools plus the `quiz_me` prompt
- `notes_core.py` — Shared per-user note, PDF extraction, quiz progress, weak-subject, and streak logic used by both `server.py` and `app.py`
- `db.py` — SQLite (`app.db`) schema (`users`, `notes`, `quiz_results`, `wrong_answers`, `planner_plans`, `activity_dates`) and one-time legacy data migration
- `templates/index.html` & `templates/login.html` — Navy + gold responsive UI (Home, My Notes, Quiz Mode, Study Tools, Ask Notes, Progress, Google Sign-In)
- `static/style.css` & `static/script.js` — Theme variables, layout styling, and vanilla JS interactivity
- `uploads/` — Per-user note files stored under `uploads/<user_id>/<subject>/` (ignored by Git)
- `.env` — Stores API keys and OAuth secrets locally (ignored by Git)

## MCP Architecture

When `USE_MCP=1` (enabled by default), **Quiz Mode** (`/api/quiz/generate`), **Ask Notes** (`/api/chat`), and **Quiz Result Saving** (`/api/quiz/result`) route through the MCP client/server instead of reading notes directly inside Flask:

- Flask passes only the signed-in user's id (`STUDYBUDDY_USER_ID`) to `server.py` via `mcp_client.py` (no API keys or OAuth secrets are shared with the MCP subprocess).
- Gemini receives a strict read-only allowlist of MCP tools (`list_subjects`, `list_notes`, `get_note`, `search_notes`, `get_quiz_material`), fetches the user's notes over MCP, and shows the called tools in Quiz Mode under **How this quiz was made**.
- Saving quiz results and checking weak subjects runs through `save_quiz_result` and `get_weak_subjects`. If `USE_MCP=0` or the MCP subprocess fails, Flask falls back cleanly to direct `notes_core.py` calls.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the architecture diagram, security notes, and external MCP client setup.

## Setup & Running (PowerShell)

1. Activate the virtual environment:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Configure `.env` (copy `.env.example` as a starting point):
   ```env
   GEMINI_API_KEY=your_actual_gemini_api_key
   GOOGLE_CLIENT_ID=your_google_client_id
   GOOGLE_CLIENT_SECRET=your_google_client_secret
   SECRET_KEY=your_long_random_secret_key
   USE_MCP=1
   ```
   In Google Cloud Console, register the Authorized Redirect URI: `http://localhost:5000/auth/callback`.
4. Start the Flask web app:
   ```powershell
   python app.py
   ```
   Then open **http://127.0.0.1:5000** in your browser.
5. (Optional) Test the MCP server with MCP Inspector (using an existing user id from `app.db`):
   ```powershell
   $env:STUDYBUDDY_USER_ID = "1"
   npx @modelcontextprotocol/inspector .\.venv\Scripts\python.exe server.py
   ```
