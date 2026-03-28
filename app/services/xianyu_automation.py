from __future__ import annotations

import asyncio
import hashlib
import json
import re
import sys
from collections.abc import AsyncIterator
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.config import Settings, get_settings


class XianyuAutomationService:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.skill_root = self.settings.local_skills_root / "track-xianyu-price"
        self.requirements_path = self.skill_root / "requirements.txt"
        self.search_script = self.skill_root / "scripts" / "xianyu_search.py"
        self.compare_script = self.skill_root / "scripts" / "compare_snapshots.py"
        self.snapshot_root = self.settings.project_root / "runtime" / "data" / "xianyu_snapshots"
        self.browser_profile_dir = self.settings.project_root / "runtime" / "data" / "xianyu_browser_profile"
        self.snapshot_root.mkdir(parents=True, exist_ok=True)
        self.browser_profile_dir.mkdir(parents=True, exist_ok=True)

    async def run(self, message: str, session_id: str) -> AsyncIterator[dict]:
        self._validate_paths()
        query = self._extract_query(message)
        snapshot_dir = self.snapshot_root / self._query_key(query)
        snapshot_dir.mkdir(parents=True, exist_ok=True)
        previous_snapshot = self._latest_snapshot(snapshot_dir)
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        current_snapshot = snapshot_dir / f"snapshot-{timestamp}.json"

        yield {"type": "thought_step", "payload": f"切换到自动化闲鱼工作流，目标: {query}"}
        yield {"type": "tool_status", "payload": f"session={session_id} | 准备安装依赖"}
        await self._ensure_python_dependencies()

        yield {"type": "tool_status", "payload": "准备安装或校验 Playwright Chromium 浏览器"}
        await self._ensure_playwright_browser()

        yield {"type": "tool_status", "payload": f"运行抓取脚本并生成快照: {current_snapshot}"}
        snapshot_payload = await self._run_search(query=query, headful=False, manual_login_timeout_sec=0)
        if snapshot_payload.get("error_code") == "AUTH_REQUIRED":
            yield {
                "type": "tool_status",
                "payload": "闲鱼要求登录。正在打开本机 Chrome 窗口，请在 120 秒内扫码完成登录。",
            }
            snapshot_payload = await self._run_search(query=query, headful=True, manual_login_timeout_sec=120)
        if snapshot_payload.get("error"):
            raise RuntimeError(str(snapshot_payload["error"]))
        self._write_json(current_snapshot, snapshot_payload)

        compare_payload: dict[str, Any] | None = None
        compare_path: Path | None = None
        if previous_snapshot is not None:
            compare_path = snapshot_dir / f"diff-{timestamp}.json"
            yield {
                "type": "tool_status",
                "payload": f"发现历史快照，执行比价对比: {previous_snapshot.name} -> {current_snapshot.name}",
            }
            compare_payload = await self._run_json_command(
                [
                    sys.executable,
                    str(self.compare_script),
                    "--previous",
                    str(previous_snapshot),
                    "--current",
                    str(current_snapshot),
                    "--json",
                ],
                cwd=self.skill_root,
            )
            self._write_json(compare_path, compare_payload)
        else:
            yield {"type": "tool_status", "payload": "未找到历史快照，本次仅生成首个快照"}

        summary = self._format_summary(
            query=query,
            snapshot=snapshot_payload,
            snapshot_path=current_snapshot,
            previous_snapshot=previous_snapshot,
            compare_payload=compare_payload,
            compare_path=compare_path,
        )
        yield {
            "type": "xianyu_result",
            "payload": {
                "query": query,
                "snapshot": snapshot_payload,
                "snapshot_path": str(current_snapshot),
                "previous_snapshot_path": str(previous_snapshot) if previous_snapshot is not None else None,
                "compare": compare_payload,
                "compare_path": str(compare_path) if compare_path is not None else None,
            },
        }
        yield {"type": "assistant_chunk", "payload": summary}

    def _validate_paths(self) -> None:
        missing = [
            path
            for path in (self.skill_root, self.requirements_path, self.search_script, self.compare_script)
            if not path.exists()
        ]
        if missing:
            raise FileNotFoundError("Xianyu automation resources are missing: " + ", ".join(str(path) for path in missing))

    async def _ensure_python_dependencies(self) -> None:
        await self._run_command(
            [sys.executable, "-m", "pip", "install", "-r", str(self.requirements_path)],
            cwd=self.skill_root,
        )

    async def _ensure_playwright_browser(self) -> None:
        await self._run_command(
            [sys.executable, "-m", "playwright", "install", "chromium"],
            cwd=self.skill_root,
        )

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
            if process.returncode != 0:
                detail = stderr.strip() or stdout.strip() or f"exit code {process.returncode}"
                raise RuntimeError(f"Command failed: {' '.join(args)}\n{detail}") from exc
            raise RuntimeError(f"Command did not return valid JSON: {' '.join(args)}") from exc
        if not isinstance(payload, dict):
            raise RuntimeError(f"Command returned unexpected JSON payload: {' '.join(args)}")
        if process.returncode != 0 and stderr.strip():
            payload.setdefault("stderr", stderr.strip())
        return payload

    async def _run_search(self, *, query: str, headful: bool, manual_login_timeout_sec: int) -> dict[str, Any]:
        args = [
            sys.executable,
            str(self.search_script),
            "--query",
            query,
            "--max-results",
            "12",
            "--json",
            "--browser-profile-dir",
            str(self.browser_profile_dir),
        ]
        if headful:
            args.append("--headful")
        if manual_login_timeout_sec > 0:
            args.extend(["--manual-login-timeout-sec", str(manual_login_timeout_sec)])
        return await self._run_json_command(args, cwd=self.skill_root)

    async def _run_command(self, args: list[str], cwd: Path) -> tuple[str, str]:
        process = await asyncio.create_subprocess_exec(
            *args,
            cwd=str(cwd),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout_bytes, stderr_bytes = await process.communicate()
        stdout = stdout_bytes.decode("utf-8", errors="replace")
        stderr = stderr_bytes.decode("utf-8", errors="replace")
        if process.returncode != 0:
            detail = stderr.strip() or stdout.strip() or f"exit code {process.returncode}"
            raise RuntimeError(f"Command failed: {' '.join(args)}\n{detail}")
        return stdout, stderr

    def _extract_query(self, message: str) -> str:
        stripped = message.strip()
        quoted = re.findall(r'["“](.+?)["”]', stripped)
        if quoted:
            return quoted[0].strip()

        extracted = stripped
        noise_patterns = [
            r"请帮我",
            r"帮我",
            r"麻烦你",
            r"我想",
            r"我要",
            r"请",
            r"闲鱼",
            r"xianyu",
            r"goofish",
            r"价格分析",
            r"价格追踪",
            r"价格",
            r"比价",
            r"对比快照",
            r"快照",
            r"查询",
            r"查一下",
            r"查查",
            r"搜索",
            r"搜一下",
            r"看看",
            r"自动",
            r"安装playwright",
            r"playwright",
            r"chromium",
            r"脚本",
            r"生成",
            r"运行",
            r"执行",
            r"一下",
            r"然后",
            r"并且",
            r"并",
        ]
        for pattern in noise_patterns:
            extracted = re.sub(pattern, " ", extracted, flags=re.IGNORECASE)
        extracted = re.sub(r"[，。,.？?！!：:;；()（）\[\]{}]", " ", extracted)
        extracted = re.sub(r"\s+", " ", extracted).strip(" -_")
        return extracted or stripped

    def _query_key(self, query: str) -> str:
        digest = hashlib.sha1(query.encode("utf-8")).hexdigest()[:12]
        return f"query-{digest}"

    def _latest_snapshot(self, snapshot_dir: Path) -> Path | None:
        snapshots = sorted(snapshot_dir.glob("snapshot-*.json"))
        return snapshots[-1] if snapshots else None

    def _write_json(self, path: Path, payload: dict[str, Any]) -> None:
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def _format_summary(
        self,
        *,
        query: str,
        snapshot: dict[str, Any],
        snapshot_path: Path,
        previous_snapshot: Path | None,
        compare_payload: dict[str, Any] | None,
        compare_path: Path | None,
    ) -> str:
        lines = [
            f"目标: {query}",
            f"快照已保存: {snapshot_path}",
            f"抓取来源: {snapshot.get('source', 'unknown')}",
            f"样本数: {snapshot.get('sample_count', 0)}",
        ]

        price_range = snapshot.get("range")
        median = snapshot.get("median")
        if isinstance(price_range, dict):
            lines.append(f"价格区间: {price_range.get('min')} - {price_range.get('max')}")
        if median is not None:
            lines.append(f"中位数: {median}")

        suspicious = snapshot.get("suspicious") or []
        if suspicious:
            lines.append("疑似异常低价:")
            for item in suspicious[:5]:
                lines.append(f"- {item.get('price_text') or item.get('price')} | {item.get('title')}")

        listings = snapshot.get("listings") or []
        if listings:
            lines.append("当前样本:")
            for item in listings[:5]:
                lines.append(f"- {item.get('price_text') or item.get('price')} | {item.get('title')}")

        notes = snapshot.get("notes") or []
        if notes:
            lines.append("补充说明:")
            for note in notes[:4]:
                lines.append(f"- {note}")

        if previous_snapshot is not None and compare_payload is not None and compare_path is not None:
            lines.append(f"对比基线: {previous_snapshot}")
            lines.append(f"比价结果已保存: {compare_path}")
            sample_count = compare_payload.get("sample_count") or {}
            median_info = compare_payload.get("median") or {}
            lines.append(
                "样本变化: "
                f"{sample_count.get('previous')} -> {sample_count.get('current')} "
                f"(delta={sample_count.get('delta')})"
            )
            lines.append(
                "中位数变化: "
                f"{median_info.get('previous')} -> {median_info.get('current')} "
                f"(delta={median_info.get('delta')})"
            )

            changed = compare_payload.get("changed") or []
            if changed:
                lines.append("同款价格变化:")
                for item in changed[:5]:
                    lines.append(
                        f"- {item.get('title')} | {item.get('previous_price')} -> {item.get('current_price')} "
                        f"(delta={item.get('delta')})"
                    )
        else:
            lines.append("本次是该查询的首个快照，暂无历史比价结果。")

        return "\n".join(lines)