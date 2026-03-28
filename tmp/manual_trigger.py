#!/usr/bin/env python3
"""
Manually trigger the Jenkins build by calling the functions directly from the script
"""
import sys
import base64
import json
import ssl
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, build_opener

# Configuration from the trigger script
DEFAULT_JOB_URL = "https://earth-build.esri.com:8080/job/Mac-ArcGIS-Nova-Daily-Build/"
DEFAULT_USERNAME = "admin"
DEFAULT_PASSWORD = "Abc@12345"
DEFAULT_TIMEOUT = 30

def _normalize_job_url(job_url: str) -> str:
    normalized = job_url.strip()
    if not normalized:
        raise ValueError("Job URL is required.")
    if not normalized.endswith("/"):
        normalized += "/"
    return normalized

def _auth_header(username: str, password: str) -> str:
    token = base64.b64encode(f"{username}:{password}".encode("utf-8")).decode("ascii")
    return f"Basic {token}"

def _opener(insecure: bool):
    if insecure:
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        return build_opener(ssl.SSLHandler(context=context))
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

def _trigger_build():
    print("=== ATTEMPTING TO TRIGGER JENKINS BUILD ===")
    
    job_url = DEFAULT_JOB_URL
    username = DEFAULT_USERNAME
    password = DEFAULT_PASSWORD
    timeout = DEFAULT_TIMEOUT
    insecure = False
    parameters = {}
    
    try:
        normalized_job_url = _normalize_job_url(job_url)
        build_url = f"{normalized_job_url}build"
        mode = "build"
        
        print(f"Target job: {normalized_job_url}")
        print(f"Build URL: {build_url}")
        
        authorization = _auth_header(username, password)
        print("Authorization header created")
        
        # Fetch crumb
        crumb_field, crumb_value = _fetch_crumb(normalized_job_url, authorization, timeout, insecure)
        print(f"Crumb field: {crumb_field}")
        
        headers = {
            "Authorization": authorization,
            "User-Agent": "ZZClaw-Jenkins-Skill/1.0",
        }
        if crumb_field and crumb_value:
            headers[crumb_field] = crumb_value
            print("Crumb header added")
        
        request = Request(build_url, method="POST")
        for key, value in headers.items():
            request.add_header(key, value)
        
        print("Sending POST request to trigger build...")
        opener = _opener(insecure)
        
        with opener.open(request, timeout=timeout) as response:
            print(f"Response status: {response.status}")
            print(f"Response headers: {dict(response.headers)}")
            
            triggered = response.status in {200, 201, 202, 302}
            queue_location = response.headers.get("Location")
            
            print(f"\n=== BUILD TRIGGER RESULT ===")
            print(f"Build triggered: {triggered}")
            print(f"Job URL: {normalized_job_url}")
            print(f"Build URL: {build_url}")
            print(f"Mode: {mode}")
            print(f"Status code: {response.status}")
            if queue_location:
                print(f"Queue location: {queue_location}")
            
            return {
                "triggered": triggered,
                "job_url": normalized_job_url,
                "build_url": build_url,
                "status_code": response.status,
                "queue_location": queue_location,
                "mode": mode
            }
            
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace").strip()
        print(f"\n=== BUILD TRIGGER FAILED ===")
        print(f"HTTP Error: {exc.code}")
        print(f"Error details: {detail}")
        print(f"Queue location: {exc.headers.get('Location')}")
        return {
            "triggered": False,
            "job_url": job_url,
            "error": f"HTTP {exc.code}: {detail}",
            "status_code": exc.code,
            "queue_location": exc.headers.get("Location")
        }
        
    except URLError as exc:
        print(f"\n=== BUILD TRIGGER FAILED ===")
        print(f"URL Error: {exc.reason}")
        return {
            "triggered": False,
            "job_url": job_url,
            "error": str(exc.reason),
            "status_code": None
        }
        
    except Exception as e:
        print(f"\n=== BUILD TRIGGER FAILED ===")
        print(f"Unexpected error: {e}")
        return {
            "triggered": False,
            "job_url": job_url,
            "error": str(e),
            "status_code": None
        }

# Execute the trigger
result = _trigger_build()