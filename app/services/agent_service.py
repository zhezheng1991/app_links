from __future__ import annotations

import asyncio
import subprocess
import sys
from collections.abc import AsyncIterator
from pathlib import Path
from re import Match, compile

from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, FilesystemBackend
from langchain.agents.middleware.types import AgentMiddleware, ToolCallRequest
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver

from app.config import get_settings


def _resolve_script_path(script_path: str) -> Path:
    settings = get_settings()
    raw_path = Path(script_path)

    if script_path.startswith("/skills/local/"):
        raw_path = settings.local_skills_root / script_path.removeprefix("/skills/local/")
    elif script_path.startswith("/skills/remote/"):
        raw_path = settings.remote_skills_root / script_path.removeprefix("/skills/remote/")
    elif not raw_path.is_absolute():
        raw_path = settings.workspace_root / raw_path

    resolved = raw_path.resolve()
    try:
        resolved.relative_to(settings.workspace_root)
    except ValueError as exc:
        raise ValueError("script_path must stay within workspace root") from exc

    if resolved.suffix.lower() != ".py":
        raise ValueError("only .py scripts are allowed")
    if not resolved.is_file():
        raise ValueError(f"script not found: {resolved}")
    return resolved


@tool
def run_local_python_script(
    script_path: str,
    script_args: list[str] | None = None,
    timeout_seconds: int = 120,
) -> str:
    """Run a local Python script under the current workspace and return stdout/stderr.

    Args:
        script_path: Relative path from workspace root, or /skills/local/... / /skills/remote/... path.
        script_args: Optional command arguments for the script.
        timeout_seconds: Script timeout in seconds.
    """
    try:
        resolved_script = _resolve_script_path(script_path)
    except ValueError as exc:
        return f"error: {exc}"

    run_args = script_args or []
    command = [sys.executable, str(resolved_script), *run_args]
    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
            cwd=str(get_settings().workspace_root),
        )
    except subprocess.TimeoutExpired:
        return f"error: script timed out after {timeout_seconds}s"
    except OSError as exc:
        return f"error: failed to run script: {exc}"

    stdout = completed.stdout.strip()
    stderr = completed.stderr.strip()
    parts = [f"exit_code: {completed.returncode}"]
    if stdout:
        parts.append(f"stdout:\n{stdout}")
    if stderr:
        parts.append(f"stderr:\n{stderr}")
    return "\n\n".join(parts)


class SkillHitMiddleware(AgentMiddleware):
    def __init__(self) -> None:
        self._pattern = compile(r"^/skills/(?P<scope>local|remote)/(?P<slug>[^/]+)/SKILL\.md$")

    def wrap_tool_call(self, request: ToolCallRequest, handler):
        result = handler(request)
        self._emit_skill_hit(request, result)
        return result

    async def awrap_tool_call(self, request: ToolCallRequest, handler):
        result = await handler(request)
        self._emit_skill_hit(request, result)
        return result

    def _emit_skill_hit(self, request: ToolCallRequest, result: object) -> None:
        match = self._match_skill_path(request)
        if match is None or self._is_error_result(result):
            return
        request.runtime.stream_writer(
            {
                "event": "skill_hit",
                "scope": match.group("scope"),
                "slug": match.group("slug"),
                "path": request.tool_call.get("args", {}).get("file_path"),
            }
        )

    def _match_skill_path(self, request: ToolCallRequest) -> Match[str] | None:
        if request.tool_call.get("name") != "read_file":
            return None
        file_path = request.tool_call.get("args", {}).get("file_path")
        if not isinstance(file_path, str):
            return None
        return self._pattern.match(file_path)

    @staticmethod
    def _is_error_result(result: object) -> bool:
        if isinstance(result, str):
            return result.lower().startswith("error")
        status = getattr(result, "status", None)
        return status == "error"


class AgentService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self._agent = None
        self._checkpointer = MemorySaver()

    def get_agent(self):
        if self._agent is None:
            backend = lambda _runtime: CompositeBackend(
                default=FilesystemBackend(
                    root_dir=str(self.settings.workspace_root),
                    virtual_mode=True,
                ),
                routes={
                    "/skills/local/": FilesystemBackend(
                        root_dir=str(self.settings.local_skills_root),
                        virtual_mode=True,
                    ),
                    "/skills/remote/": FilesystemBackend(
                        root_dir=str(self.settings.remote_skills_root),
                        virtual_mode=True,
                    ),
                },
            )
            model = ChatOpenAI(
                model=self.settings.model_name,
                api_key=self.settings.openai_api_key,
                base_url=self.settings.openai_base_url,
                timeout=self.settings.openai_timeout_seconds,
            )
            self._agent = create_deep_agent(
                model=model,
                backend=backend,
                tools=[run_local_python_script],
                checkpointer=self._checkpointer,
                middleware=[SkillHitMiddleware()],
                system_prompt=(
                    "You are a workspace assistant running inside a project-hosted service. "
                    "Use the current project root as the default workspace unless configured otherwise. "
                    "Before answering, check whether the request matches a local or remote skill and read the most relevant SKILL.md first. "
                    "For questions about macOS, local machine details, CPU, chip, memory, disk, network, system version, or hardware/software environment, "
                    "you must first read /skills/local/get-mac-system-info/SKILL.md before answering. "
                    "If a relevant skill exists, follow that skill's procedure and constraints instead of answering from general knowledge alone."
                ),
                skills=["/skills/local", "/skills/remote"],
            )
        return self._agent

    async def stream_chat(self, message: str, session_id: str) -> AsyncIterator[dict]:
        agent = self.get_agent()
        config = {"configurable": {"thread_id": session_id}}
        yield {"type": "tool_status", "payload": "请求已发送，正在等待模型响应"}
        try:
            stream = agent.astream(
                {"messages": [{"role": "user", "content": message}]},
                config=config,
                stream_mode=["messages", "updates", "tasks", "custom"],
                version="v2",
            )
            async for chunk in stream:
                event = self._normalize_event(chunk)
                if event is None:
                    continue
                yield event
        except AttributeError:
            # Fallback to a synthetic stream if the installed deepagents version does not expose async stream helpers.
            result = await asyncio.to_thread(
                agent.invoke,
                {"messages": [{"role": "user", "content": message}]},
                config,
            )
            final_message = result["messages"][-1].content if result.get("messages") else ""
            yield {"type": "assistant_chunk", "payload": final_message}
        yield {"type": "message_completed"}

    @staticmethod
    def _normalize_event(chunk: object) -> dict | None:
        if not isinstance(chunk, dict):
            text = AgentService._stringify_message_content(chunk)
            return {"type": "assistant_chunk", "payload": text} if text else None

        chunk_type = chunk.get("type")
        if chunk_type == "messages":
            message, metadata = chunk.get("data", (None, {}))
            text = AgentService._stringify_message_content(message)
            if not text:
                return None
            return {
                "type": "assistant_chunk",
                "payload": text,
                "meta": {
                    "node": metadata.get("langgraph_node"),
                    "step": metadata.get("langgraph_step"),
                },
            }

        if chunk_type == "updates":
            data = chunk.get("data", {})
            if not data:
                return None
            summary = []
            for name, value in data.items():
                if name == "__metadata__":
                    continue
                if isinstance(value, dict):
                    summary.append(f"{name}: {', '.join(value.keys())}")
                else:
                    summary.append(f"{name}: {type(value).__name__}")
            if not summary:
                return None
            return {"type": "thought_step", "payload": " | ".join(summary)}

        if chunk_type == "tasks":
            data = chunk.get("data", {})
            if not isinstance(data, dict) or not data.get("name"):
                return None
            if "result" in data or "error" in data or "interrupts" in data:
                status = "failed" if data.get("error") else "completed"
                result = data.get("result")
                result_summary = ", ".join(result.keys()) if isinstance(result, dict) else ""
                payload = f"{data['name']} [{status}]"
                if data.get("error"):
                    payload += f": {data['error']}"
                elif result_summary:
                    payload += f": {result_summary}"
                return {"type": "tool_status", "payload": payload}
            triggers = ", ".join(data.get("triggers", []))
            payload = f"{data['name']} started"
            if triggers:
                payload += f" via {triggers}"
            return {"type": "tool_status", "payload": payload}

        if chunk_type == "custom":
            data = chunk.get("data", {})
            if not isinstance(data, dict) or data.get("event") != "skill_hit":
                return None
            return {
                "type": "skill_hit",
                "payload": {
                    "scope": data.get("scope"),
                    "slug": data.get("slug"),
                    "path": data.get("path"),
                },
            }

        return None

    @staticmethod
    def _stringify_message_content(message: object) -> str:
        content = getattr(message, "content", message)
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            parts: list[str] = []
            for item in content:
                if isinstance(item, str):
                    parts.append(item)
                elif isinstance(item, dict):
                    text = item.get("text")
                    if isinstance(text, str):
                        parts.append(text)
            return "".join(parts)
        return ""
