import os
import sys

# Import MCPServer (renamed from FastMCP in mcp 2.x) from the official mcp SDK.
from mcp.server.mcpserver import MCPServer
# Import ToolError so tools can return clear, friendly error messages when something goes wrong.
from mcp.server.mcpserver.exceptions import ToolError
# Import MCPError and INVALID_PARAMS so prompts can also return clear error messages on bad input.
from mcp.shared.exceptions import MCPError
from mcp_types import INVALID_PARAMS

# Import database and shared note/quiz logic so both the MCP server and Flask web app share one source of truth.
import db
import notes_core
from notes_core import StudyBuddyError

# Create the MCP server instance; naming it "mcp" lets the `mcp` CLI find it automatically.
mcp = MCPServer("AI Personal Study Buddy")

_CONFIG_ERROR_MSG = "No StudyBuddy user configured. Set STUDYBUDDY_USER_ID."


def _resolve_startup_user() -> tuple[int | None, str | None]:
    """Resolve the signed-in StudyBuddy user from STUDYBUDDY_USER_ID or STUDYBUDDY_USER_EMAIL."""
    raw_id = os.getenv("STUDYBUDDY_USER_ID", "").strip()
    if raw_id:
        try:
            uid = int(raw_id)
        except ValueError:
            print(
                f"[MCP Server] Invalid STUDYBUDDY_USER_ID={raw_id!r}.",
                file=sys.stderr,
                flush=True,
            )
            return None, _CONFIG_ERROR_MSG
        if uid <= 0 or db.get_user_by_id(uid) is None:
            print(
                f"[MCP Server] User id {uid} does not exist in app.db.",
                file=sys.stderr,
                flush=True,
            )
            return None, _CONFIG_ERROR_MSG
        return uid, None

    raw_email = os.getenv("STUDYBUDDY_USER_EMAIL", "").strip()
    if raw_email:
        user = db.get_user_by_email(raw_email)
        if user is None:
            print(
                f"[MCP Server] User email {raw_email!r} does not exist in app.db.",
                file=sys.stderr,
                flush=True,
            )
            return None, _CONFIG_ERROR_MSG
        return int(user["id"]), None

    print(
        "[MCP Server] Warning: neither STUDYBUDDY_USER_ID nor STUDYBUDDY_USER_EMAIL is set.",
        file=sys.stderr,
        flush=True,
    )
    return None, _CONFIG_ERROR_MSG


_ACTIVE_USER_ID, _USER_CONFIG_ERROR = _resolve_startup_user()


def _run_tool(fn, *args, **kwargs):
    """Run a user-scoped helper from notes_core and convert errors into MCP ToolError."""
    if _ACTIVE_USER_ID is None:
        raise ToolError(_USER_CONFIG_ERROR or _CONFIG_ERROR_MSG)
    try:
        return fn(*args, user_id=_ACTIVE_USER_ID, **kwargs)
    except StudyBuddyError as exc:
        raise ToolError(exc.message) from exc


@mcp.tool()
def add_note(subject: str, title: str, content: str) -> str:
    """Save a study note as a Markdown file under uploads/<user_id>/<subject>/<title>.md and register it in app.db.

    Overwrites the note if one with the same subject and title already exists for this user.
    """
    return _run_tool(notes_core.add_note, subject, title, content)


@mcp.tool()
def list_subjects() -> list[str]:
    """List all subject folders saved for the configured user in app.db."""
    return _run_tool(notes_core.list_subjects)


@mcp.tool()
def list_notes(subject: str) -> list[str]:
    """List all note titles inside a given subject saved in app.db and uploads/."""
    return _run_tool(notes_core.list_notes, subject)


@mcp.tool()
def get_note(subject: str, title: str) -> str:
    """Read and return the full content of a specific study note from uploads/."""
    return _run_tool(notes_core.get_note, subject, title)


@mcp.tool()
def search_notes(keyword: str) -> list[dict[str, str]]:
    """Search all saved notes in app.db and uploads/ across every subject for a keyword (case-insensitive).

    Returns a list of matches, each containing subject, title, and a short snippet.
    """
    return _run_tool(notes_core.search_notes, keyword)


@mcp.tool()
def delete_note(subject: str, title: str) -> str:
    """Delete a specific study note from app.db and uploads/<user_id>/<subject>/."""
    return _run_tool(notes_core.delete_note, subject, title)


@mcp.tool()
def get_quiz_material(subject: str, topic: str | None = None) -> str:
    """Return study notes from app.db and uploads/ for a subject combined into one text for quiz generation.

    If a topic is provided, only notes whose title or content matches the topic are included.
    """
    return _run_tool(notes_core.get_quiz_material, subject, topic)


@mcp.tool()
def save_quiz_result(subject: str, score: float, total: float) -> str:
    """Save a completed quiz score with the current date and time into app.db (quiz_results).

    Validates that score and total are valid numbers, total > 0, and 0 <= score <= total.
    """
    return _run_tool(notes_core.save_quiz_result, subject, score, total)


@mcp.tool()
def get_progress() -> str:
    """Return all past quiz results from app.db and the average percentage score for each subject."""
    return _run_tool(notes_core.get_progress)


@mcp.tool()
def get_weak_subjects() -> str:
    """Return subjects from app.db whose average quiz score is below 60%."""
    return _run_tool(notes_core.get_weak_subjects)


# Register a reusable MCP prompt template using @mcp.prompt().
@mcp.prompt()
def quiz_me(
    subject: str,
    number_of_questions: int = 5,
    difficulty: str = "medium",
) -> str:
    """Create a step-by-step quiz prompt for the AI using the student's saved notes."""
    # Clean up the subject text and make sure it is not empty.
    clean_subject = subject.strip()
    if not clean_subject:
        raise MCPError(INVALID_PARAMS, "Subject cannot be empty.")

    # Make sure the student asked for at least 1 question.
    if number_of_questions < 1:
        raise MCPError(INVALID_PARAMS, "number_of_questions must be at least 1.")

    # Normalize difficulty to lowercase and verify it is easy, medium, or hard.
    clean_difficulty = difficulty.strip().lower()
    difficulty_guides = {
        "easy": "easy (direct recall of facts and definitions stated in the notes)",
        "medium": "medium (understanding concepts, relationships, and explanations from the notes)",
        "hard": "hard (application and reasoning based on ideas in the notes)",
    }
    if clean_difficulty not in difficulty_guides:
        raise MCPError(
            INVALID_PARAMS,
            "Difficulty must be 'easy', 'medium', or 'hard'.",
        )

    difficulty_description = difficulty_guides[clean_difficulty]

    # Return clear instructions that tell the AI exactly how to run the quiz.
    return f"""You are my AI Personal Study Buddy. Quiz me on the subject "{clean_subject}".

Quiz settings:
- Subject: {clean_subject}
- Number of questions: {number_of_questions}
- Difficulty: {difficulty_description}

Follow these rules strictly:
1. First, call `get_quiz_material` for the subject "{clean_subject}".
   - If the subject has no notes or is not found, stop and tell me to add notes first.
2. Create all {number_of_questions} questions ONLY from the notes returned by `get_quiz_material`. Never use outside knowledge.
3. Ask ONE multiple-choice question at a time with 4 options labeled A, B, C, and D.
4. Wait for my answer before moving on to the next question.
5. After I answer each question:
   - Tell me clearly whether my answer is correct or wrong.
   - Show the correct answer.
   - Give a one-line explanation based strictly on the notes.
6. Match the {clean_difficulty} difficulty level:
   - easy = direct recall
   - medium = understanding
   - hard = application and reasoning
7. After the last question is answered, show my total score (for example, 4/5) and call `save_quiz_result` with `subject`, `score`, and `total`.
8. Then call `get_weak_subjects` and suggest what I should revise next."""


# Start the MCP server only when this file is run directly.
if __name__ == "__main__":
    # Run using stdio (standard input/output), which local MCP clients and the Inspector use.
    mcp.run()
