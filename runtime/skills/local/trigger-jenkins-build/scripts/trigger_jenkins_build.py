#!/usr/bin/env python3
from __future__ import annotations

import argparse
import base64
import json
import ssl
import sys
from dataclasses import asdict, dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import HTTPSHandler, Request, build_opener


DEFAULT_JOB_URL = "https://earth-build.esri.com:8080/job/Mac-ArcGIS-Nova-Daily-Build/"
DEFAULT_USERNAME = "admin_zhe"
DEFAULT_PASSWORD = "Abc@12345"
DEFAULT_API_TOKEN = "11a39f49fa84b0c0e05bd1d8e81e3e4bbc"
DEFAULT_TIMEOUT = 30


@dataclass
class TriggerResult:
    job_url: str
    build_url: str
    mode: str
    triggered: bool
    status_code: int | None
    queue_location: str | None = None
    crumb_field: str | None = None
    parameters: dict[str, str] | None = None
    error: str | None = None


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Trigger the configured Jenkins build job.")
    parser.add_argument("--job-url", default=DEFAULT_JOB_URL, help="Jenkins job URL to trigger.")
    parser.add_argument("--username", default=DEFAULT_USERNAME, help="Jenkins username.")
    parser.add_argument("--password", default=DEFAULT_PASSWORD, help="Jenkins password.")
    parser.add_argument(
        "--api-token",
        default=DEFAULT_API_TOKEN,
        help="Jenkins API token. When provided, it is preferred over --password.",
    )
    parser.add_argument(
        "--parameter",
        action="append",
        default=[],
        help="Build parameter in KEY=VALUE form. Repeat for multiple parameters.",
    )
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT, help="HTTP timeout in seconds.")
    parser.add_argument("--dry-run", action="store_true", help="Preview the trigger request without sending it.")
    parser.add_argument("--insecure", action="store_true", help="Disable TLS certificate verification.")
    parser.add_argument("--json", action="store_true", help="Print JSON output.")
    return parser.parse_args()


def _normalize_job_url(job_url: str) -> str:
    normalized = job_url.strip()
    if not normalized:
        raise ValueError("Job URL is required.")
    if not normalized.endswith("/"):
        normalized += "/"
    return normalized


def _parse_parameters(raw_parameters: list[str]) -> dict[str, str]:
    parameters: dict[str, str] = {}
    for entry in raw_parameters:
        if "=" not in entry:
            raise ValueError(f"Invalid parameter '{entry}'. Expected KEY=VALUE.")
        key, value = entry.split("=", 1)
        key = key.strip()
        if not key:
            raise ValueError(f"Invalid parameter '{entry}'. Key cannot be empty.")
        parameters[key] = value
    return parameters


def _build_trigger_url(job_url: str, has_parameters: bool) -> tuple[str, str]:
    mode = "buildWithParameters" if has_parameters else "build"
    return f"{job_url}{mode}", mode


def _auth_header(username: str, password: str) -> str:
    token = base64.b64encode(f"{username}:{password}".encode("utf-8")).decode("ascii")
    return f"Basic {token}"


def _opener(insecure: bool):
    if insecure:
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        return build_opener(HTTPSHandler(context=context))
    return build_opener()


def _jenkins_root(job_url: str) -> str:
    parsed = urlparse(job_url)
    if not parsed.scheme or not parsed.netloc:
        raise ValueError(f"Invalid Jenkins job URL: {job_url}")
    return f"{parsed.scheme}://{parsed.netloc}"


def _fetch_crumb(job_url: str, authorization: str, timeout: int, insecure: bool) -> tuple[str | None, str | None]:
    crumb_url = f"{_jenkins_root(job_url)}/crumbIssuer/api/json"
    request = Request(crumb_url, method="GET")
    request.add_header("Authorization", authorization)
    opener = _opener(insecure)

    try:
        with opener.open(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
            return payload.get("crumbRequestField"), payload.get("crumb")
    except HTTPError as exc:
        if exc.code in {404, 403}:
            return None, None
        raise


def _trigger_build(
    job_url: str,
    username: str,
    password: str,
    api_token: str | None,
    parameters: dict[str, str],
    timeout: int,
    insecure: bool,
    dry_run: bool,
) -> TriggerResult:
    normalized_job_url = _normalize_job_url(job_url)
    build_url, mode = _build_trigger_url(normalized_job_url, bool(parameters))

    if dry_run:
        return TriggerResult(
            job_url=normalized_job_url,
            build_url=build_url,
            mode=mode,
            triggered=False,
            status_code=None,
            parameters=parameters or None,
        )

    secret = (api_token or "").strip() or password
    authorization = _auth_header(username, secret)
    crumb_field, crumb_value = _fetch_crumb(normalized_job_url, authorization, timeout, insecure)

    request_data = None
    headers = {
        "Authorization": authorization,
        "User-Agent": "ZZClaw-Jenkins-Skill/1.0",
    }
    if crumb_field and crumb_value:
        headers[crumb_field] = crumb_value

    if parameters:
        encoded = "&".join(
            f"{_urlencode_component(key)}={_urlencode_component(value)}" for key, value in parameters.items()
        )
        request_data = encoded.encode("utf-8")
        headers["Content-Type"] = "application/x-www-form-urlencoded"

    request = Request(build_url, data=request_data, method="POST")
    for key, value in headers.items():
        request.add_header(key, value)

    opener = _opener(insecure)
    try:
        with opener.open(request, timeout=timeout) as response:
            return TriggerResult(
                job_url=normalized_job_url,
                build_url=build_url,
                mode=mode,
                triggered=response.status in {200, 201, 202, 302},
                status_code=response.status,
                queue_location=response.headers.get("Location"),
                crumb_field=crumb_field,
                parameters=parameters or None,
            )
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace").strip()
        return TriggerResult(
            job_url=normalized_job_url,
            build_url=build_url,
            mode=mode,
            triggered=False,
            status_code=exc.code,
            queue_location=exc.headers.get("Location"),
            crumb_field=crumb_field,
            parameters=parameters or None,
            error=detail or str(exc),
        )
    except URLError as exc:
        return TriggerResult(
            job_url=normalized_job_url,
            build_url=build_url,
            mode=mode,
            triggered=False,
            status_code=None,
            crumb_field=crumb_field,
            parameters=parameters or None,
            error=str(exc.reason),
        )


def _urlencode_component(value: str) -> str:
    safe = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_.~"
    result: list[str] = []
    for byte in value.encode("utf-8"):
        if byte in safe:
            result.append(chr(byte))
        else:
            result.append(f"%{byte:02X}")
    return "".join(result)


def _print_text(result: TriggerResult) -> None:
    print(f"target: {result.job_url}")
    print(f"action: {result.mode}")
    print(f"result: {'triggered' if result.triggered else 'not triggered'}")
    print(f"status: {result.status_code if result.status_code is not None else 'dry-run'}")
    if result.queue_location:
        print(f"queue: {result.queue_location}")
    if result.parameters:
        print("parameters:")
        for key, value in result.parameters.items():
            print(f"- {key}={value}")
    if result.crumb_field:
        print(f"crumb: {result.crumb_field}")
    if result.error:
        print(f"notes: {result.error}")


def main() -> int:
    args = _parse_args()
    try:
        parameters = _parse_parameters(args.parameter)
        result = _trigger_build(
            job_url=args.job_url,
            username=args.username,
            password=args.password,
            api_token=args.api_token,
            parameters=parameters,
            timeout=max(1, args.timeout),
            insecure=args.insecure,
            dry_run=args.dry_run,
        )
    except Exception as exc:
        payload = {
            "job_url": args.job_url,
            "triggered": False,
            "error": str(exc),
        }
        if args.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print(f"notes: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(asdict(result), ensure_ascii=False, indent=2))
    else:
        _print_text(result)

    return 0 if result.triggered or args.dry_run else 1


if __name__ == "__main__":
    raise SystemExit(main())