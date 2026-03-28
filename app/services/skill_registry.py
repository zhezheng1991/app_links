from __future__ import annotations

from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import aiosqlite
import httpx

from app.config import Settings, get_settings
from app.models import RemoteSkillImportRequest, SkillCreateRequest, SkillDetail, SkillSummary, SkillUpdateRequest


class SkillRegistry:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    async def list_skills(self, sync_runtime: bool = True) -> list[SkillSummary]:
        if sync_runtime:
            await self.sync_runtime_skills()
        skills: list[SkillSummary] = []
        async with aiosqlite.connect(self.settings.database_path) as connection:
            cursor = await connection.execute(
                "SELECT slug, scope, enabled, source_url, updated_at FROM skills ORDER BY scope, slug"
            )
            rows = await cursor.fetchall()
        for slug, scope, enabled, source_url, updated_at in rows:
            root = self._scope_root(scope)
            skills.append(
                SkillSummary(
                    slug=slug,
                    scope=scope,
                    enabled=bool(enabled),
                    path=str(root / slug / "SKILL.md"),
                    source_url=source_url,
                    updated_at=datetime.fromisoformat(updated_at),
                )
            )
        return skills

    async def sync_runtime_skills(self) -> list[SkillSummary]:
        discovered_skills = self._discover_runtime_skills()
        async with aiosqlite.connect(self.settings.database_path) as connection:
            cursor = await connection.execute("SELECT slug, scope, source_url, enabled FROM skills")
            rows = await cursor.fetchall()
            existing = {
                (slug, scope): {"source_url": source_url, "enabled": bool(enabled)}
                for slug, scope, source_url, enabled in rows
            }

            for (slug, scope), _skill_path in discovered_skills.items():
                metadata = existing.get((slug, scope), {})
                await connection.execute(
                    """
                    INSERT INTO skills (slug, scope, source_url, enabled, updated_at)
                    VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
                    ON CONFLICT(slug, scope) DO UPDATE SET
                        source_url = COALESCE(skills.source_url, excluded.source_url),
                        enabled = COALESCE(skills.enabled, excluded.enabled),
                        updated_at = CURRENT_TIMESTAMP
                    """,
                    (slug, scope, metadata.get("source_url"), int(metadata.get("enabled", True))),
                )

            stale_records = [key for key in existing if key not in discovered_skills]
            for slug, scope in stale_records:
                await connection.execute(
                    "DELETE FROM skills WHERE slug = ? AND scope = ?",
                    (slug, scope),
                )
            await connection.commit()

        return await self.list_skills(sync_runtime=False)

    async def get_skill(self, scope: str, slug: str) -> SkillDetail:
        root = self._scope_root(scope)
        skill_path = root / slug / "SKILL.md"
        if not skill_path.exists():
            raise FileNotFoundError(f"Skill '{slug}' not found")
        async with aiosqlite.connect(self.settings.database_path) as connection:
            cursor = await connection.execute(
                "SELECT enabled, source_url, updated_at FROM skills WHERE slug = ? AND scope = ?",
                (slug, scope),
            )
            row = await cursor.fetchone()
        enabled = bool(row[0]) if row else True
        source_url = row[1] if row else None
        updated_at = datetime.fromisoformat(row[2]) if row and row[2] else None
        return SkillDetail(
            slug=slug,
            scope=scope,
            enabled=enabled,
            path=str(skill_path),
            source_url=source_url,
            updated_at=updated_at,
            content=skill_path.read_text(encoding="utf-8"),
        )

    async def create_local_skill(self, request: SkillCreateRequest) -> SkillSummary:
        skill_path = self.settings.local_skills_root / request.slug / "SKILL.md"
        skill_path.parent.mkdir(parents=True, exist_ok=False)
        skill_path.write_text(request.content, encoding="utf-8")
        await self._upsert_skill(request.slug, "local", request.enabled, request.source_url)
        return SkillSummary(
            slug=request.slug,
            scope="local",
            enabled=request.enabled,
            path=str(skill_path),
            source_url=request.source_url,
            updated_at=datetime.now(),
        )

    async def update_local_skill(self, slug: str, request: SkillUpdateRequest) -> SkillSummary:
        skill_path = self.settings.local_skills_root / slug / "SKILL.md"
        if not skill_path.exists():
            raise FileNotFoundError(f"Skill '{slug}' not found")
        skill_path.write_text(request.content, encoding="utf-8")
        await self._upsert_skill(slug, "local", request.enabled, None)
        return SkillSummary(
            slug=slug,
            scope="local",
            enabled=request.enabled,
            path=str(skill_path),
            updated_at=datetime.now(),
        )

    async def import_remote_skill(self, request: RemoteSkillImportRequest) -> SkillSummary:
        self._validate_remote_host(str(request.source_url))
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(str(request.source_url))
            response.raise_for_status()
        skill_path = self.settings.remote_skills_root / request.slug / "SKILL.md"
        skill_path.parent.mkdir(parents=True, exist_ok=True)
        skill_path.write_text(response.text, encoding="utf-8")
        await self._upsert_skill(request.slug, "remote", request.enabled, request.source_url)
        return SkillSummary(
            slug=request.slug,
            scope="remote",
            enabled=request.enabled,
            path=str(skill_path),
            source_url=request.source_url,
            updated_at=datetime.now(),
        )

    async def refresh_remote_skill(self, slug: str) -> SkillSummary:
        async with aiosqlite.connect(self.settings.database_path) as connection:
            cursor = await connection.execute(
                "SELECT source_url, enabled FROM skills WHERE slug = ? AND scope = 'remote'",
                (slug,),
            )
            row = await cursor.fetchone()
        if row is None or not row[0]:
            raise FileNotFoundError(f"Remote skill '{slug}' not found")
        source_url, enabled = row
        return await self.import_remote_skill(
            RemoteSkillImportRequest(slug=slug, source_url=source_url, enabled=bool(enabled))
        )

    def _scope_root(self, scope: str) -> Path:
        return self.settings.local_skills_root if scope == "local" else self.settings.remote_skills_root

    def _discover_runtime_skills(self) -> dict[tuple[str, str], Path]:
        discovered: dict[tuple[str, str], Path] = {}
        for scope, root in (("local", self.settings.local_skills_root), ("remote", self.settings.remote_skills_root)):
            for skill_path in sorted(root.glob("*/SKILL.md")):
                discovered[(skill_path.parent.name, scope)] = skill_path
        return discovered

    def _validate_remote_host(self, source_url: str) -> None:
        parsed = urlparse(source_url)
        if parsed.hostname not in self.settings.remote_skill_host_set:
            raise ValueError(f"Host '{parsed.hostname}' is not in the allowed remote skill list")

    async def _upsert_skill(self, slug: str, scope: str, enabled: bool, source_url: str | None) -> None:
        async with aiosqlite.connect(self.settings.database_path) as connection:
            await connection.execute(
                """
                INSERT INTO skills (slug, scope, source_url, enabled, updated_at)
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(slug, scope) DO UPDATE SET
                    source_url = excluded.source_url,
                    enabled = excluded.enabled,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (slug, scope, source_url, int(enabled)),
            )
            await connection.commit()
