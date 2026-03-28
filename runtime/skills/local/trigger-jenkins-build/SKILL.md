---
name: trigger-jenkins-build
description: 'Trigger the configured Jenkins job from this skill folder only. Use for 构建nova项目, 启动nova daily build, 触发 Jenkins 构建任务, 启动 Mac-ArcGIS-Nova-Daily-Build, launching a Jenkins build with bundled credentials, checking queue location headers, and optionally passing build parameters without modifying host-project code.'
argument-hint: '构建请求, optional branch, parameter list, or dry-run request'
user-invocable: true
---

# Trigger Jenkins Build

Use this skill when the user wants to start the configured Jenkins task at the following job URL:

- https://earth-build.esri.com:8080/job/Mac-ArcGIS-Nova-Daily-Build/

This skill is self-contained. Keep the operational logic inside this folder. Do not modify host-project services, APIs, frontend code, or runtime wiring just to trigger Jenkins.

Bundled default credentials for this skill currently use:

- username: `admin_zhe`
- API token authentication preferred over account password

## Bundled Resources

- Trigger script: `scripts/trigger_jenkins_build.py`
- Usage notes: `references/usage.md`

## When to Use

- The user asks to start the Mac-ArcGIS-Nova-Daily-Build Jenkins job
- The user says 构建nova项目, 构建 Nova, 启动 nova 构建, or 触发 nova daily build
- The user wants to trigger the configured Jenkins task from chat
- The user wants to pass optional Jenkins parameters without changing project code
- The user wants a dry-run preview of the Jenkins request before actually triggering it

## Important Constraints

- Only use the bundled script in this folder to trigger the job.
- Do not modify host-project code or add new API routes just to launch Jenkins.
- Do not print the password in normal summaries.
- Prefer API token authentication over account password when both are available.
- Prefer the Jenkins crumb flow when the server exposes a crumb issuer.
- If Jenkins rejects the request because of auth, CSRF, or certificate issues, report the specific blocker instead of claiming the build started.

## Procedure

### 1. Confirm whether this is a real trigger or a preview

If the user is only asking how it works, use dry-run first.

If the user explicitly wants to start the build, run the trigger script without dry-run.

### 2. Trigger the bundled script

Use tool `run_local_python_script`.

- `script_path`: `runtime/skills/local/trigger-jenkins-build/scripts/trigger_jenkins_build.py`
- basic `script_args`: `[]`
- dry-run `script_args`: `["--dry-run"]`
- parameters `script_args`: `["--parameter", "BRANCH=main", "--parameter", "CLEAN=true"]`
- JSON mode `script_args`: `["--json"]`

### 3. Interpret the response

The script returns structured fields such as:

- job_url
- build_url
- triggered
- status_code
- queue_location
- mode

When parameters are provided, the script automatically switches from `build` to `buildWithParameters`.

### 4. Summarize the result

Keep the response short and factual:

- target job
- whether trigger succeeded
- HTTP status
- queue location if returned
- parameters used if any
- blocker if trigger failed

## Response Format

Use short sections:

- target
- action
- result
- queue
- notes

## Fallback Behavior

If the trigger fails:

1. State the exact HTTP or TLS/auth blocker.
2. Do not claim the Jenkins task started.
3. Suggest rerunning with `--dry-run` or `--insecure` only if the error indicates certificate verification problems.