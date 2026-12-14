"""Smoke test for server.py over MCP stdio: lists tools and invokes list_subjects."""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

WORKSPACE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WORKSPACE_DIR))

import db  # noqa: E402
import mcp_client  # noqa: E402
import notes_core  # noqa: E402


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        orig_db = db.DB_PATH
        orig_uploads = db.UPLOADS_DIR
        try:
            db.DB_PATH = tmp_path / "smoke.db"
            db.UPLOADS_DIR = tmp_path / "uploads"
            db.init_db()

            user = db.upsert_google_user(
                google_sub="smoke-sub-1",
                email="smoke@example.com",
                name="Smoke Student",
            )
            uid = int(user["id"])
            notes_core.add_note(
                "Biology",
                "Cell_Structure",
                "Mitochondria produce ATP for cellular respiration.",
                user_id=uid,
            )

            tools = mcp_client.list_tools(uid)
            tool_names = [t["name"] for t in tools]
            print("MCP tools exposed:", tool_names)

            expected_tools = {
                "add_note",
                "list_subjects",
                "list_notes",
                "get_note",
                "search_notes",
                "delete_note",
                "get_quiz_material",
                "save_quiz_result",
                "get_progress",
                "get_weak_subjects",
            }
            missing = expected_tools - set(tool_names)
            assert not missing, f"Missing expected MCP tools: {missing}"

            # Confirm user_id is never exposed as a tool input parameter
            for tool in tools:
                props = (tool.get("input_schema") or {}).get("properties") or {}
                assert "user_id" not in props, f"Tool {tool['name']} exposes user_id!"

            subjects = mcp_client.call_tool(uid, "list_subjects")
            print("list_subjects() returned:", subjects)
            assert subjects == ["Biology"], f"Unexpected subjects: {subjects}"

            # Confirm minimal subprocess env contains no secrets
            minimal_env = mcp_client.build_minimal_mcp_env(uid)
            assert minimal_env["STUDYBUDDY_USER_ID"] == str(uid)
            for forbidden in ("GEMINI_API_KEY", "GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET", "SECRET_KEY"):
                assert forbidden not in minimal_env, f"Secret env leaked to MCP env: {forbidden}"

            print("MCP SMOKE TEST PASSED!")
        finally:
            db.DB_PATH = orig_db
            db.UPLOADS_DIR = orig_uploads


if __name__ == "__main__":
    main()
