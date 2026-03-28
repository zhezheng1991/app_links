#!/usr/bin/env python3
from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import statistics
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote

try:
    from playwright.async_api import TimeoutError as PlaywrightTimeoutError
    from playwright.async_api import async_playwright
except ImportError:
    async_playwright = None
    PlaywrightTimeoutError = Exception


SEARCH_URL = "https://www.goofish.com/search?q={query}"
SEARCH_API = "mtop.taobao.idlemtopsearch.pc.search"
AUTH_RET_MARKERS = ("RGV587_ERROR", "FAIL_SYS_TOKEN_EMPTY", "SESSION_EXPIRED")
BROWSER_ARGS = ["--disable-blink-features=AutomationControlled"]
INIT_SCRIPT = """
Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
Object.defineProperty(navigator, 'languages', {get: () => ['zh-CN', 'zh', 'en-US', 'en']});
Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4]});
window.chrome = { runtime: {} };
"""
LOCATION_RE = re.compile(
    r"同城|北京|上海|广州|深圳|杭州|苏州|成都|武汉|西安|重庆|天津|南京|郑州|长沙|合肥|宁波|无锡|东莞|佛山|青岛|沈阳|大连|厦门|福州|济南|昆明|南宁|哈尔滨|长春|太原|石家庄|南昌|贵阳|海口|兰州|银川|呼和浩特|乌鲁木齐|珠海|中山|惠州|嘉兴|绍兴|金华|台州|温州|常州|南通|徐州|扬州|镇江|泰州"
)
SHIPPING_RE = re.compile(r"包邮|邮费|运费|到付")
SELLER_RE = re.compile(r"卖家|信用|芝麻|想要|浏览")

EXTRACT_JS = r"""
(limit) => {
  const normalize = (value) => {
    return (value || "")
      .replace(/\u00a0/g, " ")
      .replace(/\r/g, "")
      .replace(/\t+/g, " ")
      .replace(/\n{2,}/g, "\n")
      .replace(/[ ]{2,}/g, " ")
      .trim();
  };

  const priceRegex = /(?:¥|￥)\s*(\d+(?:\.\d+)?)/g;
  const nodes = Array.from(document.querySelectorAll("a[href], article, li, div"));
  const rows = [];
  const seen = new Set();

  for (const node of nodes) {
    const anchor = node.matches("a[href]") ? node : node.querySelector("a[href]");
    if (!anchor || !anchor.href) {
      continue;
    }

    const href = anchor.href;
    if (!(href.includes("goofish.com") || href.includes("item"))) {
      continue;
    }

    const text = normalize(node.innerText || anchor.innerText || anchor.getAttribute("title"));
    if (!text || text.length < 6) {
      continue;
    }

    const prices = Array.from(text.matchAll(priceRegex))
      .map((match) => Number(match[1]))
      .filter((value) => !Number.isNaN(value));
    if (!prices.length) {
      continue;
    }

    const lines = text.split("\n").map((line) => line.trim()).filter(Boolean);
    const title = lines.find((line) => !/[¥￥]/.test(line) && line.length >= 4) || lines[0] || normalize(anchor.getAttribute("title"));
    if (!title) {
      continue;
    }

    const key = `${href}|${prices[0]}|${title}`;
    if (seen.has(key)) {
      continue;
    }
    seen.add(key);

    rows.push({
      title,
      price: prices[0],
      price_text: `¥${prices[0]}`,
      url: href,
      raw_text: text,
    });

    if (rows.length >= limit) {
      break;
    }
  }

  return rows;
}
"""


@dataclass
class Listing:
    title: str
    price: float
    price_text: str
    url: str
    raw_text: str
    shipping_text: str | None = None
    location: str | None = None
    seller: str | None = None


class XianyuAuthRequired(RuntimeError):
    pass


class XianyuLoginTimeout(RuntimeError):
    pass


def _clean_text(value: str | None) -> str:
    if not value:
        return ""
    return re.sub(r"\s+", " ", value.replace("\xa0", " ")).strip()


def _extract_price(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        match = re.search(r"(\d+(?:\.\d+)?)", value.replace(",", ""))
        if match:
            return float(match.group(1))
    return None


def _normalize_url(value: Any) -> str:
    text = _clean_text(str(value or ""))
    if not text:
        return ""
    if text.startswith("//"):
        return f"https:{text}"
    if text.startswith("/"):
        return f"https://www.goofish.com{text}"
    return text


def _iter_nodes(value: Any):
    if isinstance(value, dict):
        yield value
        for nested in value.values():
            yield from _iter_nodes(nested)
    elif isinstance(value, list):
        for nested in value:
            yield from _iter_nodes(nested)


def _pick_text(node: dict[str, Any], keys: tuple[str, ...]) -> str:
    for key in keys:
        value = node.get(key)
        if isinstance(value, str) and _clean_text(value):
            return _clean_text(value)
    return ""


def _pick_price(node: dict[str, Any], keys: tuple[str, ...]) -> tuple[float | None, str]:
    for key in keys:
        value = node.get(key)
        price = _extract_price(value)
        if price is not None:
            if isinstance(value, str) and ("¥" in value or "￥" in value):
                return price, _clean_text(value)
            return price, f"¥{price:g}"
    return None, ""


def _extract_listings_from_api(payload: dict[str, Any], max_results: int) -> list[Listing]:
    rows: list[Listing] = []
    seen: set[str] = set()
    for node in _iter_nodes(payload):
        title = _pick_text(node, ("title", "itemTitle", "mainTitle", "subject", "name", "desc"))
        price, price_text = _pick_price(
            node,
            ("price", "priceText", "salePrice", "itemPrice", "displayPrice", "transPrice"),
        )
        url = _normalize_url(
            node.get("itemUrl")
            or node.get("targetUrl")
            or node.get("url")
            or node.get("detailUrl")
            or node.get("actionUrl")
        )
        if not title or price is None or not url:
            continue
        if "goofish.com" not in url and "item.taobao.com" not in url and "/item" not in url:
            continue
        location = _pick_text(node, ("location", "city", "area", "region", "distance")) or None
        shipping_text = _pick_text(node, ("postage", "freight", "shippingText", "serviceText")) or None
        seller = _pick_text(node, ("sellerName", "userNickName", "nick", "seller", "userName")) or None
        raw_parts = [title, price_text]
        for part in (location, shipping_text, seller):
            if part:
                raw_parts.append(part)
        key = f"{url}|{price}|{title}"
        if key in seen:
            continue
        seen.add(key)
        rows.append(
            Listing(
                title=title,
                price=price,
                price_text=price_text or f"¥{price:g}",
                url=url,
                raw_text="\n".join(raw_parts),
                shipping_text=shipping_text,
                location=location,
                seller=seller,
            )
        )
        if len(rows) >= max_results:
            break
    return rows


def _is_auth_payload(payload: dict[str, Any]) -> bool:
    ret = " ".join(str(item) for item in payload.get("ret") or [])
    data = payload.get("data") or {}
    login_url = str(data.get("url") or "")
    return any(marker in ret for marker in AUTH_RET_MARKERS) or "mini_login" in login_url


def _browser_profile_dir(value: str | None) -> Path | None:
    if not value:
        return None
    path = Path(value).expanduser().resolve()
    path.mkdir(parents=True, exist_ok=True)
    return path


def _enrich_listing(item: dict[str, Any]) -> Listing:
    raw_text = _clean_text(item.get("raw_text"))
    lines = [line.strip() for line in raw_text.split("\n") if line.strip()]
    shipping_text = next((line for line in lines if SHIPPING_RE.search(line)), None)
    location = next((line for line in lines if LOCATION_RE.search(line)), None)
    seller = next((line for line in lines if SELLER_RE.search(line)), None)
    return Listing(
        title=_clean_text(item.get("title")),
        price=float(item.get("price")),
        price_text=_clean_text(item.get("price_text")) or f"¥{item.get('price')}",
        url=_clean_text(item.get("url")),
        raw_text=raw_text,
        shipping_text=shipping_text,
        location=location,
        seller=seller,
    )


def _iqr_outliers(prices: list[float]) -> list[float]:
    if len(prices) < 4:
        return []
    ordered = sorted(prices)
    midpoint = len(ordered) // 2
    lower = ordered[:midpoint]
    upper = ordered[midpoint + (0 if len(ordered) % 2 == 0 else 1) :]
    q1 = statistics.median(lower)
    q3 = statistics.median(upper)
    iqr = q3 - q1
    floor = q1 - 1.5 * iqr
    return [price for price in ordered if price < floor]


def _build_summary(query: str, listings: list[Listing], source: str, notes: list[str] | None = None) -> dict[str, Any]:
    prices = [item.price for item in listings]
    if not prices:
        return {
            "query": query,
            "extracted_at": datetime.now(timezone.utc).isoformat(),
            "source": source,
            "sample_count": 0,
            "range": None,
            "median": None,
            "suspicious": [],
            "listings": [],
            "notes": notes or ["No normalized listings were extracted from the page."],
        }

    suspicious_prices = set(_iqr_outliers(prices))
    suspicious = [asdict(item) for item in listings if item.price in suspicious_prices]
    return {
        "query": query,
        "extracted_at": datetime.now(timezone.utc).isoformat(),
        "source": source,
        "sample_count": len(listings),
        "range": {"min": min(prices), "max": max(prices)},
        "median": statistics.median(prices),
        "suspicious": suspicious,
        "listings": [asdict(item) for item in listings],
        "notes": (notes or []) + [
            "Results depend on current ranking, region, login state, and whether Xianyu serves a verification page.",
            "Treat a single minimum price as a possible outlier, not as the market truth.",
        ],
    }


async def _capture_search_payload(page, timeout_ms: int, manual_login_timeout_sec: int) -> dict[str, Any] | None:
    payload_queue: asyncio.Queue[dict[str, Any]] = asyncio.Queue()

    def on_response(response):
        if SEARCH_API not in response.url:
            return

        async def consume() -> None:
            try:
                payload = await response.json()
            except Exception:
                return
            await payload_queue.put(payload)

        asyncio.create_task(consume())

    page.on("response", on_response)
    deadline = asyncio.get_running_loop().time() + timeout_ms / 1000
    auth_payload: dict[str, Any] | None = None
    while True:
        remaining = deadline - asyncio.get_running_loop().time()
        if remaining <= 0:
            break
        try:
            payload = await asyncio.wait_for(payload_queue.get(), timeout=remaining)
        except TimeoutError:
            break
        if _is_auth_payload(payload):
            auth_payload = payload
            break
        if payload.get("ret") and any("SUCCESS" in str(item) for item in payload.get("ret", [])):
            return payload

    if auth_payload is not None and manual_login_timeout_sec > 0:
        manual_deadline = asyncio.get_running_loop().time() + manual_login_timeout_sec
        while True:
            remaining = manual_deadline - asyncio.get_running_loop().time()
            if remaining <= 0:
                raise XianyuLoginTimeout("Xianyu login did not complete before the manual login timeout expired.")
            try:
                payload = await asyncio.wait_for(payload_queue.get(), timeout=remaining)
            except TimeoutError as exc:
                raise XianyuLoginTimeout("Xianyu login did not complete before the manual login timeout expired.") from exc
            if _is_auth_payload(payload):
                continue
            if payload.get("ret") and any("SUCCESS" in str(item) for item in payload.get("ret", [])):
                return payload

    if auth_payload is not None:
        raise XianyuAuthRequired("Xianyu search requires login. Re-run with a persistent profile and manual login enabled.")
    return None


async def _fetch_listings(
    query: str,
    max_results: int,
    headless: bool,
    timeout_ms: int,
    browser_profile_dir: Path | None,
    manual_login_timeout_sec: int,
) -> tuple[list[Listing], str, list[str]]:
    if async_playwright is None:
        raise RuntimeError(
            "Playwright is not installed. Run: pip install playwright && python -m playwright install chromium"
        )

    url = SEARCH_URL.format(query=quote(query))
    async with async_playwright() as playwright:
        if browser_profile_dir is not None:
            context = await playwright.chromium.launch_persistent_context(
                user_data_dir=str(browser_profile_dir),
                channel="chrome",
                headless=headless,
                args=BROWSER_ARGS,
                locale="zh-CN",
                timezone_id="Asia/Shanghai",
                viewport={"width": 1440, "height": 1280},
                user_agent=(
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/123.0.0.0 Safari/537.36"
                ),
            )
        else:
            browser = await playwright.chromium.launch(channel="chrome", headless=headless, args=BROWSER_ARGS)
            context = await browser.new_context(
                locale="zh-CN",
                timezone_id="Asia/Shanghai",
                viewport={"width": 1440, "height": 1280},
                user_agent=(
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/123.0.0.0 Safari/537.36"
                ),
            )
        try:
            await context.add_init_script(INIT_SCRIPT)
            page = await context.new_page()
            page.set_default_timeout(timeout_ms)

            try:
                await page.goto(url, wait_until="domcontentloaded")
            except PlaywrightTimeoutError as exc:
                raise RuntimeError("Page load timed out while opening Xianyu search results.") from exc

            notes: list[str] = []
            if manual_login_timeout_sec > 0 and not headless:
                notes.append("Interactive login was enabled. If Xianyu showed a QR code, the browser stayed open until login finished or timed out.")

            payload = await _capture_search_payload(page, timeout_ms=timeout_ms, manual_login_timeout_sec=manual_login_timeout_sec)
            if payload is not None:
                api_rows = _extract_listings_from_api(payload, max_results)
                if api_rows:
                    notes.append("Listings were extracted from the Xianyu search API response.")
                    return api_rows, "api", notes

            await page.wait_for_timeout(2500)
            body_text = await page.locator("body").inner_text()
            if any(keyword in body_text for keyword in ("验证码", "请完成验证", "异常访问", "登录后查看", "非法访问")):
                raise RuntimeError("Xianyu returned a verification or login wall. Live extraction stopped.")

            for _ in range(2):
                await page.mouse.wheel(0, 1400)
                await page.wait_for_timeout(1000)

            raw_items = await page.evaluate(EXTRACT_JS, max_results)
            notes.append("Listings were extracted from the rendered DOM because the search API payload did not expose normalized item rows.")
            return [_enrich_listing(item) for item in raw_items], "dom", notes
        finally:
            await context.close()


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Search and summarize Xianyu listings.")
    parser.add_argument("--query", required=True, help="Search query to send to Xianyu.")
    parser.add_argument("--max-results", type=int, default=8, help="Maximum number of normalized listings to keep.")
    parser.add_argument("--timeout-ms", type=int, default=30000, help="Playwright timeout in milliseconds.")
    parser.add_argument("--headful", action="store_true", help="Run browser with UI instead of headless mode.")
    parser.add_argument("--json", action="store_true", help="Print JSON only.")
    parser.add_argument(
        "--browser-profile-dir",
        help="Persistent Chrome profile directory used to retain Xianyu login state across runs.",
    )
    parser.add_argument(
        "--manual-login-timeout-sec",
        type=int,
        default=0,
        help="When greater than zero and running headful, keep the browser open and wait for manual Xianyu login.",
    )
    return parser.parse_args()


async def _main() -> int:
    args = _parse_args()
    try:
        listings, source, notes = await _fetch_listings(
            query=args.query,
            max_results=max(1, args.max_results),
            headless=not args.headful,
            timeout_ms=max(5000, args.timeout_ms),
            browser_profile_dir=_browser_profile_dir(args.browser_profile_dir or os.getenv("XIANYU_BROWSER_PROFILE_DIR")),
            manual_login_timeout_sec=max(0, args.manual_login_timeout_sec),
        )
    except XianyuAuthRequired as exc:
        payload = {
            "error": str(exc),
            "error_code": "AUTH_REQUIRED",
            "query": args.query,
            "notes": [
                "Xianyu redirected the search API to a login wall.",
                "Run again with --headful --manual-login-timeout-sec to complete QR login and persist the session.",
            ],
        }
        if args.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print(f"查询失败: {exc}", file=sys.stderr)
        return 1
    except XianyuLoginTimeout as exc:
        payload = {
            "error": str(exc),
            "error_code": "LOGIN_TIMEOUT",
            "query": args.query,
        }
        if args.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print(f"查询失败: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        payload = {"error": str(exc), "error_code": "SEARCH_FAILED", "query": args.query}
        if args.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print(f"查询失败: {exc}", file=sys.stderr)
        return 1

    summary = _build_summary(query=args.query, listings=listings, source=source, notes=notes)
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0

    print(f"查询目标: {summary['query']}")
    print(f"样本数: {summary['sample_count']}")
    if summary["range"]:
        print(f"价格区间: {summary['range']['min']} - {summary['range']['max']}")
        print(f"中位数: {summary['median']}")
    print("列表:")
    for index, item in enumerate(summary["listings"], start=1):
        suffix = []
        if item.get("shipping_text"):
            suffix.append(item["shipping_text"])
        if item.get("location"):
            suffix.append(item["location"])
        extra = f" | {' | '.join(suffix)}" if suffix else ""
        print(f"{index}. {item['price_text']} | {item['title']}{extra}")
        print(f"   {item['url']}")
    if summary["suspicious"]:
        print("疑似异常低价:")
        for item in summary["suspicious"]:
            print(f"- {item['price_text']} | {item['title']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(_main()))