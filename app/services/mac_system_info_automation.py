from __future__ import annotations

import asyncio
import json
import sys
from collections.abc import AsyncIterator
from typing import Any


class MacSystemInfoAutomationService:
    async def run(self, message: str, session_id: str) -> AsyncIterator[dict]:
        yield {"type": "thought_step", "payload": "切换到 macOS 系统信息自动采集工作流"}
        yield {"type": "tool_status", "payload": f"session={session_id} | 运行 Python 系统信息采集命令"}

        payload = await self._collect_info()
        yield {"type": "mac_system_info_result", "payload": payload}
        yield {"type": "assistant_chunk", "payload": self._format_summary(payload)}

    async def _collect_info(self) -> dict[str, Any]:
        probe = (
            "import json,platform,subprocess;"
            "def run(cmd):\n"
            "  try:\n"
            "    return subprocess.check_output(cmd, text=True).strip()\n"
            "  except Exception:\n"
            "    return ''\n"
            "mem=run(['sysctl','-n','hw.memsize']);"
            "cpu=run(['sysctl','-n','machdep.cpu.brand_string']);"
            "sw=run(['sw_vers']);"
            "uname=run(['uname','-a']);"
            "payload={"
            "'python_version':platform.python_version(),"
            "'platform':platform.platform(),"
            "'sw_vers':sw,"
            "'uname':uname,"
            "'cpu':cpu,"
            "'memory_bytes':int(mem) if mem.isdigit() else None"
            "};"
            "print(json.dumps(payload, ensure_ascii=False))"
        )
        process = await asyncio.create_subprocess_exec(
            sys.executable,
            "-c",
            probe,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout_bytes, stderr_bytes = await process.communicate()
        stdout = stdout_bytes.decode("utf-8", errors="replace").strip()
        stderr = stderr_bytes.decode("utf-8", errors="replace").strip()
        if process.returncode != 0:
            detail = stderr or stdout or f"exit code {process.returncode}"
            raise RuntimeError(f"Python 系统信息采集失败: {detail}")
        try:
            payload = json.loads(stdout)
        except json.JSONDecodeError as exc:
            raise RuntimeError("Python 系统信息采集返回格式无效") from exc
        if not isinstance(payload, dict):
            raise RuntimeError("Python 系统信息采集返回结构无效")
        return payload

    def _format_summary(self, payload: dict[str, Any]) -> str:
        memory_bytes = payload.get("memory_bytes")
        memory_gib = None
        if isinstance(memory_bytes, int) and memory_bytes > 0:
            memory_gib = memory_bytes / (1024 ** 3)

        lines = [
            "macOS version",
            f"- {payload.get('sw_vers') or 'unknown'}",
            "hardware",
            f"- cpu/chip: {payload.get('cpu') or 'unknown'}",
            "memory",
            f"- total: {memory_gib:.1f} GiB" if memory_gib is not None else "- total: unknown",
            "notes",
            f"- python probe: {payload.get('python_version') or 'unknown'}",
        ]
        return "\n".join(lines)
