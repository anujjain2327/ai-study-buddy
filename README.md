# AI Personal Study Buddy

**Local MCP Notes + Gemini Quiz Tutor** — a Python MCP server and Flask web app that stores your study notes and helps you learn with AI quizzes, summaries, flashcards, note chat, exam practice, weak-topic revision, a study planner, and a daily study streak tracker.

## Project Structure

- `server.py` — MCP server (`MCPServer` / `FastMCP` in `mcp` 2.x) exposing note, quiz, progress, and weak-subject tools + the `quiz_me` prompt
- `app.py` — Flask web app backend serving the SaaS dashboard and Gemini API endpoints
- `notes_core.py` — Shared note, PDF extraction, quiz progress, planner, and streak logic used by both `server.py` and `app.py`
- `templates/index.html` — Single-page frontend (My Notes, Quiz Mode, Study Tools, Ask Notes, Planner, Progress)
- `static/style.css` & `static/script.js` — Light SaaS styling and plain JavaScript interactions
- `notes/` — Folder where uploaded study notes are saved per subject
- `.env` — Stores your `GEMINI_API_KEY` (ignored by Git)
- `results.json`, `wrong_answers.json`, `planner.json`, `activity.json` — Local study data files created automatically as you use the app (ignored by Git)

## Setup & Running (PowerShell)

1. Activate the virtual environment:
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```
2. Install dependencies (if setting up fresh):
   ```powershell
   pip install -r requirements.txt
   ```
3. Add your Gemini API key to `.env`:
   ```env
   GEMINI_API_KEY=your_actual_gemini_api_key
   ```
4. Start the Flask web app:
   ```powershell
   python app.py
   ```
   Then open **http://127.0.0.1:5000** in your browser.
5. (Optional) Test the MCP server with MCP Inspector:
   ```powershell
   npx @modelcontextprotocol/inspector python server.py
   ```
