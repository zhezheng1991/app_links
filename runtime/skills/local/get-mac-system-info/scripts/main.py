from __future__ import annotations

import json
import platform
import socket
import subprocess
from typing import Any


def run_command(command: list[str]) -> str:
    completed = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=False,
    )
    return completed.stdout.strip() if completed.returncode == 0 else ""


def get_mem_gib() -> float | None:
    raw = run_command(["sysctl", "-n", "hw.memsize"])
    if not raw:
        return None
    try:
        value = int(raw)
    except ValueError:
        return None
    return round(value / (1024 ** 3), 2)


def collect() -> dict[str, Any]:
    sw_vers = run_command(["sw_vers"])
    uname = run_command(["uname", "-a"])
    cpu = run_command(["sysctl", "-n", "machdep.cpu.brand_string"])
    hostname = socket.gethostname()

    return {
        "platform": platform.platform(),
        "hostname": hostname,
        "sw_vers": sw_vers,
        "uname": uname,
        "cpu": cpu,
        "memory_gib": get_mem_gib(),
    }


def main() -> None:
    print(json.dumps(collect(), ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
