---
name: track-xianyu-price
description: 'Track Xianyu prices by running the bundled script in this skill folder. Use for Goofish or Xianyu listing search, price comparison, market range estimation, suspicious low price detection, and repeated snapshot tracking without modifying the host project.'
argument-hint: 'query plus optional model, storage, condition, or price notes'
user-invocable: true
---

# Track Xianyu Price

Use this skill when the user wants to search Xianyu listings, estimate the market range for a product, compare multiple current listings, or inspect whether a low price looks suspicious.

This skill is self-contained. Keep all operational logic inside this folder. Do not require host-project code changes to perform Xianyu search or comparison.

## Bundled Resources

- Search and compare script: [scripts/xianyu_search.py](./scripts/xianyu_search.py)
- Snapshot diff script: [scripts/compare_snapshots.py](./scripts/compare_snapshots.py)
- Dependency file: [requirements.txt](./requirements.txt)
- Usage and maintenance notes: [references/usage.md](./references/usage.md)

## When to Use

- The user asks for the current Xianyu price of a product
- The user wants to compare several Xianyu listings for the same item
- The user wants a range, median, or suspicious-low-price review
- The user wants to rerun the same query later and compare snapshots

## Important Constraints

- Do not modify the host application code, API routes, or runtime service just to support this workflow.
- Prefer running the bundled script from this skill folder.
- Do not claim full platform coverage. Xianyu results can vary by login state, region, ranking, and time.
- Do not bypass login, anti-bot, or verification challenges.
- Do not equate a single minimum listing price with the real market price.
- Separate item price from shipping and negotiable wording when summarizing.
- If the site blocks automated access, switch to analyzing user-provided samples instead of pretending the scrape succeeded.

## Procedure

### 1. Clarify the target

First confirm the exact product target:

- product name and model
- storage, specification, color, or generation
- condition requirements
- bundle or accessory expectations
- whether the user wants current search only or repeated tracking

### 2. Run the bundled search script

Use tool `run_local_python_script` instead of host-project code.

- `script_path`: `runtime/skills/local/track-xianyu-price/scripts/xianyu_search.py`
- `script_args` example: `["--query", "16G DDR4 内存条", "--max-results", "12"]`
- JSON mode `script_args` example: `["--query", "16G DDR4 内存条", "--max-results", "12", "--json"]`

If dependencies are not installed, install from [requirements.txt](./requirements.txt) first and then follow the browser setup notes in [references/usage.md](./references/usage.md).

### 3. Review the normalized results

The script returns:

- extracted listings
- visible price range
- median reference price
- sample count
- suspicious outliers based on a simple robust rule

Before trusting the result, inspect whether the query accidentally mixed different models, broken items, or bundles.

### 4. Summarize for the user

Prefer a robust market summary:

- cleaned or visible range
- median reference price
- sample count
- suspiciously low listings
- notes about shipping, negotiable wording, or sample quality

### 5. Handle repeated checks

If the user is tracking over time, save the JSON output and compare later runs with the bundled diff script.

Example:

Use tool `run_local_python_script` with:

- `script_path`: `runtime/skills/local/track-xianyu-price/scripts/compare_snapshots.py`
- `script_args`: `["--previous", "snapshot-old.json", "--current", "snapshot-new.json"]`

Focus on median movement, sample-count changes, newly appeared low-price listings, and whether low-end changes are broad or just isolated outliers.

## Response Format

Use short sections:

- target
- sample summary
- price range
- suspicious items
- recommendation
- notes

## Fallback Behavior

If the script cannot run because of verification, login, or unavailable dependencies:

1. State the specific blocker.
2. Do not claim the live query succeeded.
3. Ask the user for links, screenshots, or copied listing text.
4. Analyze those samples using the same comparison rules.