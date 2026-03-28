---
name: get-mac-system-info
description: 'Collect macOS version, hardware, CPU, and memory details by running the bundled script in this skill folder.'
argument-hint: 'system info scope like version/cpu/memory/network'
user-invocable: true
---

# Get Mac System Info

## Purpose

Use this skill when the user asks for macOS machine information, hardware details, software version, CPU, memory, disk, network basics, or troubleshooting context for a Mac.

## Use This Skill For

- macOS version and build information
- Mac model, chip, CPU, memory, and storage information
- basic network and hostname diagnostics
- collecting environment details before debugging another issue

## Bundled Resources

- Script: [scripts/main.py](./scripts/main.py)

## Important Constraints

- Prefer running the bundled script via `run_local_python_script` instead of asking for host-project code changes.
- Do not reveal serial numbers, hardware UUIDs, local IP addresses, or user-identifying information unless the user explicitly asks for them.
- If script execution is unavailable in the current runtime, clearly explain the blocker and provide manual commands.

## Recommended Procedure

### 1. Run the bundled script first

Use tool `run_local_python_script` with:

- `script_path`: `runtime/skills/local/get-mac-system-info/scripts/main.py`
- `script_args`: optional list, usually empty

The script collects lightweight system information and returns JSON.

### 2. Summarize returned JSON

Summarize to human-readable sections:

- macOS version
- hardware and CPU
- memory
- hostname
- notes

### 3. Use detailed commands only when user asks for more

If the user explicitly needs deeper details, provide or run these commands:

```bash
system_profiler SPHardwareDataType SPSoftwareDataType
system_profiler SPMemoryDataType
system_profiler SPStorageDataType
system_profiler SPDisplaysDataType
```

### 4. Network diagnostics only when requested

Use:

```bash
ifconfig
networksetup -listallhardwareports
scutil --get ComputerName
scutil --get LocalHostName
scutil --get HostName
```

Only surface the minimum network details needed to answer the question.

## Response Format

When answering, organize the result into short sections:

- macOS version
- hardware
- memory
- storage
- network
- notes

Example structure:

```text
macOS version
- macOS 15.x
- build: ...

hardware
- model: ...
- chip/cpu: ...

memory
- total: ... GiB

notes
- shell execution is disabled in this environment, so the following commands should be run manually: ...
```

## Command Selection Guide

- User asks “系统版本/系统信息”: use `sw_vers`, `uname -a`
- User asks “CPU/芯片/机型”: use `sysctl -n machdep.cpu.brand_string` and optionally `system_profiler SPHardwareDataType`
- User asks “内存”: use `sysctl -n hw.memsize` and optionally `system_profiler SPMemoryDataType`
- User asks “磁盘”: use `system_profiler SPStorageDataType`
- User asks “网络”: use `hostname`, `scutil`, and only then `ifconfig` if needed

## Fallback Behavior

If script execution is not available:

1. State that the runtime does not currently allow local script execution.
2. Provide only the commands relevant to the user's request.
3. Tell the user what output to paste back for interpretation.