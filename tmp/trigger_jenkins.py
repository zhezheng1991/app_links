#!/usr/bin/env python3
"""
Execute the Jenkins trigger script by importing and calling its main function
"""
import sys
import os

# Add the script directory to path
script_dir = '/skills/local/trigger-jenkins-build/scripts'
sys.path.insert(0, script_dir)

# Import the trigger script module
try:
    import trigger_jenkins_build
    print("Successfully imported trigger_jenkins_build module")
    
    # Call the main function
    print("\n=== EXECUTING JENKINS BUILD TRIGGER ===")
    sys.argv = ['trigger_jenkins_build.py']
    exit_code = trigger_jenkins_build.main()
    
    print(f"\nExit code: {exit_code}")
    
except Exception as e:
    print(f"ERROR: Failed to execute Jenkins trigger: {e}")
    import traceback
    traceback.print_exc()