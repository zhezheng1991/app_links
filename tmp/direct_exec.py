# Attempt to execute the Jenkins trigger script
import sys
sys.path.insert(0, '/skills/local/trigger-jenkins-build/scripts')

# Try to import and run the script
try:
    import trigger_jenkins_build
    # This won't work as expected since we need to call main()
    print("Script imported successfully")
except Exception as e:
    print(f"Import failed: {e}")