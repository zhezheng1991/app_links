#!/usr/bin/env python3
"""
Execute the Jenkins trigger script and capture output
"""
import subprocess
import sys

try:
    # Execute the trigger script
    result = subprocess.run(
        [sys.executable, "/skills/local/trigger-jenkins-build/scripts/trigger_jenkins_build.py"],
        capture_output=True,
        text=True,
        timeout=30
    )
    
    print("=== JENKINS BUILD TRIGGER EXECUTION OUTPUT ===")
    print(f"Return code: {result.returncode}")
    print(f"\nSTDOUT:\n{result.stdout}")
    if result.stderr:
        print(f"\nSTDERR:\n{result.stderr}")
        
except subprocess.TimeoutExpired:
    print("ERROR: Script execution timed out after 30 seconds")
except Exception as e:
    print(f"ERROR: Failed to execute script: {e}")