# Trigger Jenkins Build Usage

This skill targets the following Jenkins job:

- <https://earth-build.esri.com:8080/job/Mac-ArcGIS-Nova-Daily-Build/>

Bundled defaults:

- username: `admin_zhe`
- API token: configured inside the bundled script and preferred for Jenkins API auth
- password: still supported as fallback

## Common Commands

Preview the request without starting a build:

```bash
python ./scripts/trigger_jenkins_build.py --dry-run
```

Start the default job:

```bash
python ./scripts/trigger_jenkins_build.py
```

Explicit token-based trigger:

```bash
python ./scripts/trigger_jenkins_build.py --username admin_zhe --api-token '<token>'
```

Start with parameters:

```bash
python ./scripts/trigger_jenkins_build.py \
  --parameter BRANCH=main \
  --parameter CLEAN=true
```

Return JSON:

```bash
python ./scripts/trigger_jenkins_build.py --json
```

If the Jenkins server uses an internal or self-signed certificate and the request fails during TLS verification:

```bash
python ./scripts/trigger_jenkins_build.py --insecure
```

## Expected Success Signals

- HTTP status `201`, `202`, `200`, or `302`
- optional `Location` header pointing to a Jenkins queue item

## Failure Notes

- `401` or `403`: wrong username/token pair or missing build permission
- `404` on crumb issuer: Jenkins may have CSRF crumbs disabled; the script will continue without a crumb
- TLS or certificate error: retry only if you trust the Jenkins server, optionally with `--insecure`
