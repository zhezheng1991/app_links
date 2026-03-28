# Usage Notes

## Purpose

This skill keeps all Xianyu querying logic inside the skill folder so maintainers only need to update this folder.

## One-time Setup

Install Python dependencies from the skill folder:

```bash
pip install -r ./requirements.txt
```

Then install the Playwright browser runtime:

```bash
python -m playwright install chromium
```

If the agent is using a project virtual environment, run the same commands with that environment's Python executable.

## Example Commands

Search current listings:

```bash
python ./scripts/xianyu_search.py --query "16G DDR4 内存条" --max-results 12
```

Capture machine-readable output for repeated comparison:

```bash
python ./scripts/xianyu_search.py --query "16G DDR4 内存条" --max-results 12 --json > snapshot.json
```

Compare two saved snapshots:

```bash
python ./scripts/compare_snapshots.py --previous snapshot-20260326.json --current snapshot-20260327.json
```

Capture a machine-readable diff result:

```bash
python ./scripts/compare_snapshots.py --previous snapshot-20260326.json --current snapshot-20260327.json --json > diff.json
```

Run with a visible browser when debugging selectors or login walls:

```bash
python ./scripts/xianyu_search.py --query "16G DDR4 内存条" --headful
```

## Maintenance Rules

- Keep Python dependencies declared in `./requirements.txt`
- Keep executable logic inside `./scripts/`
- Keep workflow instructions inside `SKILL.md`
- Keep extra documentation inside `./references/`
- Do not depend on host-project route changes or custom agent tool registration
- Prefer comparing saved JSON snapshots instead of inferring time-series changes from memory

## Known Limits

- Xianyu may return verification or login walls
- The page structure can change and may require extraction updates
- The bundled script estimates a market view from visible listings only
- The outlier logic is intentionally simple and should be reviewed when data quality is poor