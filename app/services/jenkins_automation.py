from __future__ import annotations

import asyncio
import json
import sys
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

from app.config import Settings, get_settings


class JenkinsAutomationService:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.skill_root = self.settings.local_skills_root / "trigger-jenkins-build"
        self.trigger_script = self.skill_root / "scripts" / "trigger_jenkins_build.py"

    async def run(self, message: str, session_id: str) -> AsyncIterator[dict]:
        self._validate_paths()
        args = [
            sys.executable,
            str(self.trigger_script),
            "--json",
            "--insecure",
        ]
        if "dry-run" in message.lower() or "预览" in message or "演练" in message:
            args.append("--dry-run")

        yield {"type": "thought_step", "payload": "切换到 Jenkins 自动执行工作流"}
        yield {"type": "tool_status", "payload": f"session={session_id} | 运行 Jenkins 触发脚本"}

        payload = await self._run_json_command(args, cwd=self.skill_root)
        if payload.get("error"):
            raise RuntimeError(str(payload["error"]))

        summary = self._format_summary(payload)
        yield {"type": "jenkins_result", "payload": payload}
        yield {"type": "assistant_chunk", "payload": summary}

    def _validate_paths(self) -> None:
        missing = [path for path in (self.skill_root, self.trigger_script) if not path.exists()]
        if missing:
            raise FileNotFoundError("Jenkins automation resources are missing: " + ", ".join(str(path) for path in missing))

    async def _run_json_command(self, args: list[str], cwd: Path) -> dict[str, Any]:
        process = await asyncio.create_subprocess_exec(
            *args,
            cwd=str(cwd),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout_bytes, stderr_bytes = await process.communicate()
        stdout = stdout_bytes.decode("utf-8", errors="replace")
        stderr = stderr_bytes.decode("utf-8", errors="replace")
        try:
            payload = json.loads(stdout)
        except json.JSONDecodeError as exc:
            detail = stderr.strip() or stdout.strip() or f"exit code {process.returncode}"
            raise RuntimeError(f"Command failed: {' '.join(args)}\n{detail}") from exc
        if not isinstance(payload, dict):
            raise RuntimeError(f"Unexpected JSON payload from Jenkins automation: {' '.join(args)}")
        if process.returncode != 0 and stderr.strip():
            payload.setdefault("stderr", stderr.strip())
        return payload

    def _format_summary(self, payload: dict[str, Any]) -> str:
        lines = [
            f"目标任务: {payload.get('job_url')}",
            f"执行模式: {payload.get('mode')}",
            f"触发结果: {'成功' if payload.get('triggered') else '未触发'}",
        ]
        status_code = payload.get("status_code")
        if status_code is not None:
            lines.append(f"HTTP 状态: {status_code}")
        queue_location = payload.get("queue_location")
        if queue_location:
            lines.append(f"队列地址: {queue_location}")
        if payload.get("parameters"):
            lines.append("构建参数:")
            for key, value in payload["parameters"].items():
                lines.append(f"- {key}={value}")
        if payload.get("error"):
            lines.append(f"错误: {payload['error']}")
        return "\n".join(lines)