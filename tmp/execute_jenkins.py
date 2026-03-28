import sys
import subprocess

# Execute the Jenkins trigger script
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