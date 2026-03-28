# Attempt to call the trigger script functions directly
import sys
import os

# Change to the script directory
os.chdir('/skills/local/trigger-jenkins-build/scripts')

# Import the module
try:
    import trigger_jenkins_build
    print("Successfully imported trigger_jenkins_build")
    
    # Try to call main function
    print("\nAttempting to trigger Jenkins build...")
    
    # Set up minimal arguments
    sys.argv = ['trigger_jenkins_build.py']
    
    # Call main function
    exit_code = trigger_jenkins_build.main()
    
    print(f"\nExit code: {exit_code}")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()