"""Integration tests for MCP isolation, bidirectional sync, fallback, and full Quiz/Progress loop."""

from __future__ import annotations

import asyncio
import io
import json
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

WORKSPACE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WORKSPACE_DIR))

import app as app_mod  # noqa: E402
import db  # noqa: E402
import mcp_client  # noqa: E402
import notes_core  # noqa: E402


def assert_eq(actual, expected, label: str) -> None:
    if actual != expected:
        raise AssertionError(f"{label}: expected {expected!r}, got {actual!r}")


async def _call_unconfigured_mcp(db_path: Path, uploads_dir: Path) -> str:
    """Spawn server.py with NO STUDYBUDDY_USER_ID and verify clean ToolError."""
    env = {
        "PATH": os.environ.get("PATH", ""),
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1",
        "STUDYBUDDY_DB_PATH": str(db_path),
        "STUDYBUDDY_UPLOADS_DIR": str(uploads_dir),
    }
    for os_var in ("SYSTEMROOT", "WINDIR", "TEMP", "TMP"):
        if os.environ.get(os_var):
            env[os_var] = os.environ[os_var]
    params = StdioServerParameters(
        command=sys.executable,
        args=[str(WORKSPACE_DIR / "server.py")],
        env=env,
        cwd=str(WORKSPACE_DIR),
    )
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as session:
            await session.initialize()
            res = await session.call_tool("list_subjects", {})
            assert res.is_error, "Expected ToolError when STUDYBUDDY_USER_ID is unset"
            return "\n".join(getattr(c, "text", "") for c in res.content)


def run_all_tests() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        orig_db = db.DB_PATH
        orig_uploads = db.UPLOADS_DIR
        orig_server_script = mcp_client.SERVER_SCRIPT
        orig_call_gemini = app_mod._call_gemini_response_with_retries
        orig_create_client = app_mod._create_gemini_client
        orig_use_mcp = os.environ.get("USE_MCP")

        try:
            db.DB_PATH = tmp_path / "integration.db"
            db.UPLOADS_DIR = tmp_path / "uploads"
            db.init_db()
            os.environ["USE_MCP"] = "1"

            # 1. Unconfigured MCP server returns friendly ToolError
            err_text = asyncio.run(_call_unconfigured_mcp(db.DB_PATH, db.UPLOADS_DIR))
            assert "No StudyBuddy user configured. Set STUDYBUDDY_USER_ID." in err_text
            print("[PASS] Unconfigured server returns friendly ToolError.")

            # 2. Create two users and verify strict MCP + Web isolation
            user_a = db.upsert_google_user("sub-a", "alice@example.com", "Alice")
            user_b = db.upsert_google_user("sub-b", "bob@example.com", "Bob")
            uid_a, uid_b = int(user_a["id"]), int(user_b["id"])

            # Add note via MCP client for User A and verify it appears in Flask /api/notes for User A
            msg_add = mcp_client.call_tool(
                uid_a,
                "add_note",
                {
                    "subject": "Physics",
                    "title": "Optics",
                    "content": "Refraction bends light across media boundaries (Snell's law).",
                },
            )
            assert "Saved new note 'Optics' in subject 'Physics'" in str(msg_add)

            client = app_mod.app.test_client()
            with client.session_transaction() as sess:
                sess["user_id"] = uid_a

            r_notes_a = client.get("/api/notes")
            assert_eq(r_notes_a.status_code, 200, "GET /api/notes for User A")
            assert "Physics" in r_notes_a.get_json()["notes"]
            assert r_notes_a.get_json()["notes"]["Physics"][0]["title"] == "Optics"

            # Upload PDF/TXT note via website for User B (with query string trying to spoof user_id!)
            up_b = client.post
            with client.session_transaction() as sess:
                sess["user_id"] = uid_b
            resp_up_b = client.post(
                f"/api/upload?user_id={uid_a}",
                data={"subject": "History", "file": (io.BytesIO(b"Magna Carta 1215."), "Charter.txt")},
                content_type="multipart/form-data",
            )
            assert_eq(resp_up_b.status_code, 201, "Upload by User B ignores query user_id")
            assert (db.UPLOADS_DIR / str(uid_b) / "History" / "Charter.txt").is_file()
            assert not (db.UPLOADS_DIR / str(uid_a) / "History").exists()

            # Verify website-uploaded note is immediately visible via MCP for User B, NOT User A
            subj_a = mcp_client.call_tool(uid_a, "list_subjects")
            subj_b = mcp_client.call_tool(uid_b, "list_subjects")
            assert_eq(subj_a, ["Physics"], "MCP isolation for User A")
            assert_eq(subj_b, ["History"], "MCP visibility + isolation for User B")

            # Verify User A's MCP session cannot read or delete User B's note
            try:
                mcp_client.call_tool(uid_a, "get_note", {"subject": "History", "title": "Charter"})
                raise AssertionError("User A read User B's note via MCP!")
            except mcp_client.MCPToolError as err:
                assert "was not found" in str(err)

            print("[PASS] Bidirectional MCP <-> Web sync and strict User A/B isolation.")

            # 3. Verify real MCP tool-calling loop end-to-end (with deterministic Gemini stub exercising real stdio MCP)
            call_counter = {"n": 0}
            seen_tool_names = []

            def fake_create_client():
                return object()

            def fake_gemini_response_with_retries(client_obj, model_name, contents, config=None):
                # Inspect declared tools to prove delete_note / add_note were NEVER exposed to Gemini
                if config and getattr(config, "tools", None):
                    for tool in config.tools:
                        for fd in tool.function_declarations:
                            seen_tool_names.append(fd.name)
                            assert fd.name in app_mod.MCP_READ_TOOLS_ALLOWLIST, f"Forbidden tool exposed: {fd.name}"
                            assert "delete_note" != fd.name and "add_note" != fd.name

                call_counter["n"] += 1
                if call_counter["n"] == 1:
                    fc = SimpleNamespace(name="get_quiz_material", args={"subject": "Physics"}, id="fc-1")
                    model_content = app_mod.types.Content(
                        role="model",
                        parts=[app_mod.types.Part(function_call=fc)],
                    )
                    return SimpleNamespace(
                        function_calls=[fc],
                        candidates=[SimpleNamespace(content=model_content)],
                        text="",
                    )

                # Confirm the real MCP response text from server.py/uploads/<uid_a>/Physics/Optics.md reached contents!
                serialized_contents = str(contents)
                assert "Snell" in serialized_contents, "MCP tool result was not returned to Gemini!"
                quiz_json = json.dumps(
                    [
                        {
                            "question": "Which law describes refraction bending light across media boundaries?",
                            "options": {
                                "A": "Snell's law",
                                "B": "Boyle's law",
                                "C": "Hooke's law",
                                "D": "Ohm's law",
                            },
                            "answer": "A",
                            "explanation": "Notes state refraction bends light across media boundaries (Snell's law).",
                        }
                    ]
                )
                return SimpleNamespace(function_calls=[], candidates=[], text=quiz_json)

            app_mod._create_gemini_client = fake_create_client
            app_mod._call_gemini_response_with_retries = fake_gemini_response_with_retries

            with client.session_transaction() as sess:
                sess["user_id"] = uid_a

            quiz_resp = client.post(
                "/api/quiz/generate",
                json={"subject": "Physics", "num_questions": 1, "difficulty": "easy"},
            )
            assert_eq(quiz_resp.status_code, 200, "Quiz generation via real MCP loop")
            quiz_data = quiz_resp.get_json()
            assert_eq(quiz_data["used_mcp"], True, "Quiz marked used_mcp=True")
            assert_eq(quiz_data["mcp_tools_used"], ['get_quiz_material("Physics")'], "MCP tool trace in response")
            assert "Snell" in quiz_data["questions"][0]["options"]["A"]
            assert "delete_note" not in seen_tool_names and "add_note" not in seen_tool_names

            # Save quiz result through MCP and verify Progress API reflects it
            res_save = client.post(
                "/api/quiz/result",
                json={"subject": "Physics", "score": 0, "total": 1},
            )
            assert_eq(res_save.status_code, 201, "POST /api/quiz/result through MCP")
            save_payload = res_save.get_json()
            assert_eq(save_payload["used_mcp"], True, "Save quiz result used MCP")
            assert "Physics" in save_payload["weak_subjects_summary"]

            prog_resp = client.get("/api/progress")
            assert_eq(prog_resp.status_code, 200, "GET /api/progress")
            prog_data = prog_resp.get_json()
            assert_eq(prog_data["total_quizzes"], 1, "Saved result visible in /api/progress")
            assert prog_data["streak"]["current_streak"] >= 1

            # Ask-Notes Chat through MCP
            call_counter["n"] = 0
            chat_resp = client.post(
                "/api/chat",
                json={"subject": "Physics", "question": "What bends light?"},
            )
            # Note: fake returns quiz_json as answer text when parser=None; what matters is MCP tool loop ran cleanly
            assert_eq(chat_resp.status_code, 200, "POST /api/chat through MCP")
            assert_eq(chat_resp.get_json()["used_mcp"], True, "Chat used MCP")

            # Verify planner and delete still work cleanly
            plan_resp = client.post(
                "/api/planner",
                json={"exam_date": "2026-12-30", "subjects": "Physics", "hours_per_day": 2},
            )
            assert_eq(plan_resp.status_code, 201, "Planner create works")
            del_resp = client.delete("/api/notes/Physics/Optics")
            assert_eq(del_resp.status_code, 200, "Note delete works")

            # 4. Mock a failed MCP server and verify direct fallback generates quiz smoothly
            notes_core.add_note(
                "Physics",
                "FallbackNote",
                "Gravity pulls objects toward Earth with 9.8 m/s^2 acceleration.",
                user_id=uid_a,
            )
            mcp_client.SERVER_SCRIPT = tmp_path / "missing_server.py"

            def fake_fallback_gemini(client_obj, model_name, contents, config=None):
                assert "Gravity pulls objects" in str(contents)
                return SimpleNamespace(
                    function_calls=[],
                    candidates=[],
                    text=json.dumps(
                        [
                            {
                                "question": "What acceleration does gravity pull objects toward Earth with?",
                                "options": {"A": "9.8 m/s^2", "B": "1 m/s^2", "C": "50 m/s^2", "D": "0 m/s^2"},
                                "answer": "A",
                                "explanation": "FallbackNote states 9.8 m/s^2.",
                            }
                        ]
                    ),
                )

            app_mod._call_gemini_response_with_retries = fake_fallback_gemini
            fb_quiz_resp = client.post(
                "/api/quiz/generate",
                json={"subject": "Physics", "num_questions": 1, "difficulty": "easy"},
            )
            assert_eq(fb_quiz_resp.status_code, 200, "Quiz falls back smoothly when MCP fails")
            fb_data = fb_quiz_resp.get_json()
            assert_eq(fb_data["used_mcp"], False, "Fallback reports used_mcp=False")
            assert_eq(fb_data["mcp_tools_used"], [], "Fallback reports empty tools list")
            assert "9.8" in fb_data["questions"][0]["options"]["A"]

            # Save result fallback when MCP fails
            fb_save_resp = client.post(
                "/api/quiz/result",
                json={"subject": "Physics", "score": 1, "total": 1},
            )
            assert_eq(fb_save_resp.status_code, 201, "Result save fallback succeeds")
            assert_eq(fb_save_resp.get_json()["used_mcp"], False, "Result fallback reports used_mcp=False")

            print("[PASS] End-to-end MCP loop, allowlist, progress save, chat, planner/delete, and fallback.")
        finally:
            db.DB_PATH = orig_db
            db.UPLOADS_DIR = orig_uploads
            mcp_client.SERVER_SCRIPT = orig_server_script
            app_mod._call_gemini_response_with_retries = orig_call_gemini
            app_mod._create_gemini_client = orig_create_client
            if orig_use_mcp is None:
                os.environ.pop("USE_MCP", None)
            else:
                os.environ["USE_MCP"] = orig_use_mcp


if __name__ == "__main__":
    run_all_tests()
