#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import statistics
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class Listing:
    title: str
    price: float
    url: str
    price_text: str | None = None


def _load_snapshot(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    if not isinstance(payload, dict):
        raise ValueError(f"Snapshot is not a JSON object: {path}")
    if "error" in payload:
        raise ValueError(f"Snapshot contains an error and cannot be compared: {path}")
    if "listings" not in payload or not isinstance(payload["listings"], list):
        raise ValueError(f"Snapshot is missing listings: {path}")
    return payload


def _normalize_listings(items: list[dict[str, Any]]) -> list[Listing]:
    listings: list[Listing] = []
    for item in items:
        try:
            listings.append(
                Listing(
                    title=str(item.get("title") or "").strip(),
                    price=float(item.get("price")),
                    url=str(item.get("url") or "").strip(),
                    price_text=str(item.get("price_text") or "").strip() or None,
                )
            )
        except (TypeError, ValueError):
            continue
    return listings


def _listing_key(listing: Listing) -> str:
    url = listing.url.split("?utm_")[0]
    title = " ".join(listing.title.lower().split())
    return f"{title}|{url}"


def _price_map(listings: list[Listing]) -> dict[str, Listing]:
    result: dict[str, Listing] = {}
    for listing in listings:
        key = _listing_key(listing)
        existing = result.get(key)
        if existing is None or listing.price < existing.price:
            result[key] = listing
    return result


def _median(values: list[float]) -> float | None:
    if not values:
        return None
    return float(statistics.median(values))


def _range(values: list[float]) -> dict[str, float] | None:
    if not values:
        return None
    return {"min": min(values), "max": max(values)}


def _format_delta(value: float | None) -> str:
    if value is None:
        return "N/A"
    if value > 0:
        return f"+{value:.2f}"
    return f"{value:.2f}"


def _build_compare(previous: dict[str, Any], current: dict[str, Any]) -> dict[str, Any]:
    prev_listings = _normalize_listings(previous.get("listings", []))
    curr_listings = _normalize_listings(current.get("listings", []))
    prev_prices = [item.price for item in prev_listings]
    curr_prices = [item.price for item in curr_listings]

    prev_map = _price_map(prev_listings)
    curr_map = _price_map(curr_listings)

    added = [curr_map[key] for key in curr_map.keys() - prev_map.keys()]
    removed = [prev_map[key] for key in prev_map.keys() - curr_map.keys()]

    changed = []
    for key in curr_map.keys() & prev_map.keys():
        before = prev_map[key]
        after = curr_map[key]
        if before.price != after.price:
            changed.append(
                {
                    "title": after.title or before.title,
                    "url": after.url or before.url,
                    "previous_price": before.price,
                    "current_price": after.price,
                    "delta": after.price - before.price,
                }
            )

    changed.sort(key=lambda item: abs(item["delta"]), reverse=True)
    added.sort(key=lambda item: item.price)
    removed.sort(key=lambda item: item.price)

    prev_median = _median(prev_prices)
    curr_median = _median(curr_prices)
    prev_range = _range(prev_prices)
    curr_range = _range(curr_prices)

    return {
        "query": current.get("query") or previous.get("query"),
        "previous_snapshot": previous.get("extracted_at"),
        "current_snapshot": current.get("extracted_at"),
        "sample_count": {
            "previous": len(prev_listings),
            "current": len(curr_listings),
            "delta": len(curr_listings) - len(prev_listings),
        },
        "median": {
            "previous": prev_median,
            "current": curr_median,
            "delta": None if prev_median is None or curr_median is None else curr_median - prev_median,
        },
        "range": {
            "previous": prev_range,
            "current": curr_range,
        },
        "added": [listing.__dict__ for listing in added],
        "removed": [listing.__dict__ for listing in removed],
        "changed": changed,
    }


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Compare two Xianyu snapshot JSON files.")
    parser.add_argument("--previous", required=True, help="Older snapshot JSON path.")
    parser.add_argument("--current", required=True, help="Newer snapshot JSON path.")
    parser.add_argument("--json", action="store_true", help="Print JSON only.")
    return parser.parse_args()


def _print_text(summary: dict[str, Any]) -> None:
    print(f"查询目标: {summary.get('query') or 'N/A'}")
    print(f"旧快照: {summary.get('previous_snapshot') or 'N/A'}")
    print(f"新快照: {summary.get('current_snapshot') or 'N/A'}")
    print(
        "样本变化: "
        f"{summary['sample_count']['previous']} -> {summary['sample_count']['current']} "
        f"({_format_delta(float(summary['sample_count']['delta']))})"
    )

    median = summary["median"]
    if median["previous"] is not None and median["current"] is not None:
        print(
            "中位数变化: "
            f"{median['previous']:.2f} -> {median['current']:.2f} "
            f"({_format_delta(median['delta'])})"
        )

    price_range = summary["range"]
    if price_range["previous"] and price_range["current"]:
        print(
            "价格区间变化: "
            f"{price_range['previous']['min']:.2f}-{price_range['previous']['max']:.2f} -> "
            f"{price_range['current']['min']:.2f}-{price_range['current']['max']:.2f}"
        )

    if summary["changed"]:
        print("同款价格变化:")
        for item in summary["changed"][:10]:
            print(
                f"- {item['title']} | {item['previous_price']:.2f} -> {item['current_price']:.2f} "
                f"({_format_delta(item['delta'])})"
            )

    if summary["added"]:
        print("新增样本:")
        for item in summary["added"][:10]:
            print(f"- {item['price']:.2f} | {item['title']}")

    if summary["removed"]:
        print("消失样本:")
        for item in summary["removed"][:10]:
            print(f"- {item['price']:.2f} | {item['title']}")


def main() -> int:
    args = _parse_args()
    previous = _load_snapshot(Path(args.previous))
    current = _load_snapshot(Path(args.current))
    summary = _build_compare(previous, current)
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    _print_text(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())