import sys
sys.path.insert(0, '/skills/local/trigger-jenkins-build/scripts')

import trigger_jenkins_build
sys.exit(trigger_jenkins_build.main())