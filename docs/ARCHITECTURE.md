# StudyBuddy AI — MCP & Web Architecture

StudyBuddy AI combines a Flask web application, Google Sign-In, per-user SQLite + filesystem storage, a stdio MCP server (`server.py`), and Google Gemini function calling so both the web dashboard and external MCP clients read and write the exact same per-user data.

## End-to-End Request Flow

```mermaid
flowchart LR
    Browser["Browser UI (Navy + Gold SPA)"] -->|"HTTPS / Cookie Session"| Flask["Flask App (app.py)"]
    Flask -->|"Sync-to-Async Bridge"| MCPClient["MCP Client (mcp_client.py)"]
    MCPClient -->|"stdio Subprocess (STUDYBUDDY_USER_ID)"| MCPServer["MCP Server (server.py)"]
    MCPServer -->|"Per-User Calls"| Core["Shared Domain Logic (notes_core.py)"]
    Flask -->|"Direct Auth / Notes CRUD / Fallback"| Core
    Core --> DB["SQLite (app.db via db.py)"]
    Core --> Files["Per-User Files (uploads/<user_id>/<subject>/)"]
    Flask <-->|"Tool Declarations & Tool Loop"| Gemini["Google Gemini LLM"]
```

## Components

1. **Browser Frontend (`templates/index.html`, `templates/login.html`, `static/style.css`, `static/script.js`):**
   - Renders the public landing page, Google Sign-In screen, and authenticated sections (My Notes, Quiz Mode, Study Tools, Ask Notes, Progress).
   - Displays a **"Notes via MCP"** badge and collapsible **"How this quiz was made"** tool trace returned by `/api/quiz/generate`.
2. **Flask Web Backend (`app.py`):**
   - Handles Google OAuth 2.0 / OIDC login (`/login`, `/auth/google`, `/auth/callback`, `/logout`) via `Authlib` and enforces `@login_required_api` (`401`) and `@login_required_page` (`302`).
   - Bridges Quiz Generation (`/api/quiz/generate`), Ask-Notes Chat (`/api/chat`), and Quiz Result Saving (`/api/quiz/result`) through `mcp_client.py` when `USE_MCP=1`, automatically falling back to `notes_core.py` if MCP is disabled or unavailable.
3. **MCP Stdio Client (`mcp_client.py`):**
   - Spawns `server.py` using `sys.executable` over `mcp.client.stdio.stdio_client` + `mcp.ClientSession`.
   - Converts async MCP operations (`list_tools`, `call_tool`) cleanly for synchronous Flask routes with timeouts and deterministic subprocess shutdown.
4. **MCP Server (`server.py`):**
   - Exposes `MCPServer` tools (`add_note`, `list_subjects`, `list_notes`, `get_note`, `search_notes`, `delete_note`, `get_quiz_material`, `save_quiz_result`, `get_progress`, `get_weak_subjects`) and the `quiz_me` prompt.
   - Resolves the active user at startup from `STUDYBUDDY_USER_ID` (preferred) or `STUDYBUDDY_USER_EMAIL`. Logs only to `stderr` so stdio JSON-RPC framing is never corrupted.
5. **Shared Logic & Storage (`notes_core.py`, `db.py`):**
   - Single source of truth used by both Flask routes and MCP tools.
   - Stores users, note metadata, quiz results, wrong answers, and daily streaks in `app.db`, with note text/PDF-extracted Markdown stored under `uploads/<user_id>/<subject>/`.
6. **Gemini Function-Calling Loop (`app.py`):**
   - Passes allowlisted MCP tools as `google.genai.types.FunctionDeclaration` definitions to Gemini, executes Gemini's requested MCP tool calls in a bounded loop (max 6 rounds, truncated at `MAX_NOTE_CHARS`), and reuses retry/fallback/error-mapping helpers.

## Security Decisions

- **User Identity Never Exposed to the LLM:** None of the MCP tools in `server.py` accept a `user_id` parameter. The user id is pinned inside the server subprocess via `STUDYBUDDY_USER_ID` from Flask's signed session cookie, preventing prompt injection from accessing another user's notes.
- **Per-Feature Tool Allowlist:** Quiz generation and Ask-Notes Chat expose only read-only note tools (`list_subjects`, `list_notes`, `get_note`, `search_notes`, `get_quiz_material`). Mutating tools (`add_note`, `delete_note`, `save_quiz_result`) are filtered out of Gemini's declarations and blocked if requested by the model.
- **Minimal Subprocess Environment:** `mcp_client.py` starts `server.py` with only `PATH`, Python UTF-8 essentials, required Windows OS runtime vars, and `STUDYBUDDY_USER_ID`. Secrets such as `GEMINI_API_KEY`, `GOOGLE_CLIENT_SECRET`, and `SECRET_KEY` are never passed to the MCP subprocess.
- **Database & File Ownership Enforcement:** Every query in `notes_core.py` filters by `WHERE user_id = ?` using parameterized SQL, and every note path is verified with `.resolve()` and `.is_relative_to(...)` against `uploads/<user_id>/`.

## Connecting an External MCP Client

Any MCP-compatible client (such as MCP Inspector, Claude Desktop, or Cursor) can connect to your personal workspace in `app.db` and `uploads/<user_id>/` by launching `server.py` with either `STUDYBUDDY_USER_ID` or `STUDYBUDDY_USER_EMAIL`:

```powershell
# PowerShell example using MCP Inspector for user id 1
$env:STUDYBUDDY_USER_ID = "1"
npx @modelcontextprotocol/inspector .venv\Scripts\python.exe server.py
```

Or by email:

```json
{
  "mcpServers": {
    "studybuddy": {
      "command": "C:\\path\\to\\ai-study-buddy\\.venv\\Scripts\\python.exe",
      "args": ["C:\\path\\to\\ai-study-buddy\\server.py"],
      "env": {
        "STUDYBUDDY_USER_EMAIL": "you@example.com"
      }
    }
  }
}
```
