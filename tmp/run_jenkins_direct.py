import subprocess
import sys

print("Executing Jenkins trigger script...")
try:
    # Run the trigger script directly
    result = subprocess.run(
        [sys.executable, "/skills/local/trigger-jenkins-build/scripts/trigger_jenkins_build.py"],
        capture_output=True,
        text=True,
        timeout=60
    )
    
    print("=== JENKINS BUILD TRIGGER EXECUTION OUTPUT ===")
    print(f"Return code: {result.returncode}")
    print(f"\nSTDOUT:\n{result.stdout}")
    if result.stderr:
        print(f"\nSTDERR:\n{result.stderr}")
        
    # Parse the output to extract key information
    output_lines = result.stdout.split('\n')
    triggered = False
    job_url = ""
    build_url = ""
    queue_location = ""
    status_code = ""
    error = ""
    
    for line in output_lines:
        if line.startswith("target:"):
            job_url = line.replace("target:", "").strip()
        elif line.startswith("action:"):
            build_url = line.replace("action:", "").strip()
        elif line.startswith("result:"):
            if "triggered" in line:
                triggered = True
        elif line.startswith("status:"):
            status_code = line.replace("status:", "").strip()
        elif line.startswith("queue:"):
            queue_location = line.replace("queue:", "").strip()
        elif line.startswith("notes:"):
            error = line.replace("notes:", "").strip()
    
    print("\n=== SUMMARY ===")
    print(f"Build triggered successfully: {triggered}")
    print(f"Job URL: {job_url}")
    print(f"Build URL: {build_url}")
    print(f"Status code: {status_code}")
    if queue_location:
        print(f"Queue location: {queue_location}")
    if error:
        print(f"Error: {error}")
        
except subprocess.TimeoutExpired:
    print("ERROR: Script execution timed out after 60 seconds")
except Exception as e:
    print(f"ERROR: Failed to execute script: {e}")