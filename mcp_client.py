"""Stdio MCP client bridge connecting Flask and Gemini to server.py safely."""

from __future__ import annotations

import asyncio
import json
import os
import sys
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any, TypeVar

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

import db

T = TypeVar("T")

BASE_DIR = Path(__file__).resolve().parent
SERVER_SCRIPT = BASE_DIR / "server.py"
DEFAULT_MCP_TIMEOUT_SECONDS = 30.0
DEFAULT_LOOP_TIMEOUT_SECONDS = 90.0


class MCPClientError(Exception):
    """Raised when the MCP server subprocess fails, times out, or cannot communicate."""


class MCPToolError(MCPClientError):
    """Raised when an MCP tool completes transport cleanly but returns is_error=True."""


def build_minimal_mcp_env(user_id: int) -> dict[str, str]:
    """Return a minimal environment containing no API keys, client secrets, or session keys."""
    if isinstance(user_id, bool) or int(user_id) <= 0:
        raise MCPClientError("Invalid user_id for MCP session.")

    env: dict[str, str] = {
        "PATH": os.environ.get("PATH", ""),
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1",
        "STUDYBUDDY_USER_ID": str(int(user_id)),
    }

    # Include only OS runtime/temp vars required by Python and SQLite on Windows.
    for os_var in ("SYSTEMROOT", "WINDIR", "TEMP", "TMP"):
        val = os.environ.get(os_var)
        if val:
            env[os_var] = val

    # Propagate non-default DB/upload overrides when automated tests run against temp folders.
    if db.DB_PATH.resolve() != (BASE_DIR / "app.db").resolve():
        env["STUDYBUDDY_DB_PATH"] = str(db.DB_PATH)
    if db.UPLOADS_DIR.resolve() != (BASE_DIR / "uploads").resolve():
        env["STUDYBUDDY_UPLOADS_DIR"] = str(db.UPLOADS_DIR)

    return env


def _extract_tool_result(result: Any) -> Any:
    """Convert an MCP CallToolResult into plain Python data or raise MCPClientError on tool error."""
    text_parts: list[str] = []
    for block in getattr(result, "content", None) or []:
        text = getattr(block, "text", None)
        if text is not None:
            text_parts.append(str(text))

    combined_text = "\n".join(text_parts).strip()

    if getattr(result, "is_error", False):
        raise MCPToolError(combined_text or "MCP tool returned an error.")

    structured = getattr(result, "structured_content", None)
    if isinstance(structured, dict):
        if "result" in structured:
            return structured["result"]
        return structured

    if combined_text:
        try:
            return json.loads(combined_text)
        except json.JSONDecodeError:
            return combined_text

    return ""


class MCPToolSession:
    """Thin async wrapper around an initialized MCP ClientSession."""

    def __init__(self, session: ClientSession, timeout_seconds: float = DEFAULT_MCP_TIMEOUT_SECONDS):
        self._session = session
        self._timeout = timeout_seconds

    async def list_tools(self) -> list[dict[str, Any]]:
        """Return MCP tool definitions with name, description, and JSON input schema."""
        resp = await asyncio.wait_for(self._session.list_tools(), timeout=self._timeout)
        tools: list[dict[str, Any]] = []
        for tool in getattr(resp, "tools", None) or []:
            schema = getattr(tool, "input_schema", None) or {"type": "object", "properties": {}}
            tools.append(
                {
                    "name": str(tool.name),
                    "description": str(getattr(tool, "description", "") or ""),
                    "input_schema": schema,
                }
            )
        return tools

    async def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> Any:
        """Invoke an MCP tool by name with JSON arguments and extract its result."""
        result = await asyncio.wait_for(
            self._session.call_tool(name, arguments or {}),
            timeout=self._timeout,
        )
        return _extract_tool_result(result)


async def _with_mcp_session_async(
    user_id: int,
    callback: Callable[[MCPToolSession], Awaitable[T]],
    per_call_timeout: float = DEFAULT_MCP_TIMEOUT_SECONDS,
    total_timeout: float = DEFAULT_LOOP_TIMEOUT_SECONDS,
) -> T:
    """Start server.py over stdio with minimal env, initialize session, run callback, and close cleanly."""
    if not SERVER_SCRIPT.is_file():
        raise MCPClientError(f"MCP server script not found at {SERVER_SCRIPT}.")

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_SCRIPT)],
        env=build_minimal_mcp_env(user_id),
        cwd=str(BASE_DIR),
    )

    def _unwrap_exc(exc: BaseException) -> BaseException:
        while isinstance(exc, BaseExceptionGroup) and exc.exceptions:
            exc = exc.exceptions[0]
        return exc

    try:
        async def _run() -> T:
            async with stdio_client(server_params) as (read_stream, write_stream):
                async with ClientSession(read_stream, write_stream) as session:
                    await asyncio.wait_for(session.initialize(), timeout=per_call_timeout)
                    bridge = MCPToolSession(session, timeout_seconds=per_call_timeout)
                    return await callback(bridge)

        return await asyncio.wait_for(_run(), timeout=total_timeout)
    except BaseException as raw_exc:
        exc = _unwrap_exc(raw_exc)
        if isinstance(exc, (MCPClientError, ValueError)) or hasattr(exc, "status_code"):
            raise exc
        if isinstance(exc, TimeoutError):
            raise MCPClientError("MCP server request timed out.") from exc
        raise MCPClientError(f"MCP client error: {exc}") from exc


def run_mcp_session(
    user_id: int,
    callback: Callable[[MCPToolSession], Awaitable[T]],
    per_call_timeout: float = DEFAULT_MCP_TIMEOUT_SECONDS,
    total_timeout: float = DEFAULT_LOOP_TIMEOUT_SECONDS,
) -> T:
    """Synchronous bridge for Flask request threads to run an async MCP session safely."""
    return asyncio.run(
        _with_mcp_session_async(
            user_id=user_id,
            callback=callback,
            per_call_timeout=per_call_timeout,
            total_timeout=total_timeout,
        )
    )


def list_tools(user_id: int, timeout: float = DEFAULT_MCP_TIMEOUT_SECONDS) -> list[dict[str, Any]]:
    """Connect to server.py for user_id and return its exposed MCP tool metadata."""
    async def _op(mcp: MCPToolSession) -> list[dict[str, Any]]:
        return await mcp.list_tools()

    return run_mcp_session(user_id, _op, per_call_timeout=timeout, total_timeout=timeout + 10.0)


def call_tool(
    user_id: int,
    tool_name: str,
    arguments: dict[str, Any] | None = None,
    timeout: float = DEFAULT_MCP_TIMEOUT_SECONDS,
) -> Any:
    """Connect to server.py for user_id, invoke one tool, and return its parsed result."""
    async def _op(mcp: MCPToolSession) -> Any:
        return await mcp.call_tool(tool_name, arguments)

    return run_mcp_session(user_id, _op, per_call_timeout=timeout, total_timeout=timeout + 10.0)
