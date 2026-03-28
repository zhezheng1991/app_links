import os
import sys

# 切换到脚本目录
os.chdir('/skills/local/trigger-jenkins-build')

# 执行构建脚本
print("🚀 正在触发 Jenkins 构建任务...")
os.system('python3 scripts/trigger_jenkins_build.py')