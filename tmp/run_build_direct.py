import sys
import os

# 切换到技能目录
os.chdir('/skills/local/trigger-jenkins-build')

# 添加脚本路径
sys.path.insert(0, 'scripts')

# 导入并运行
import trigger_jenkins_build

print("=== Jenkins Nova 项目 Mac 包构建执行开始 ===")
print(f"目标作业: {trigger_jenkins_build.DEFAULT_JOB_URL}")
print(f"用户名: {trigger_jenkins_build.DEFAULT_USERNAME}")
print("=" * 60)

# 执行构建
try:
    exit_code = trigger_jenkins_build.main()
    print(f"\n=== 构建执行完成 ===")
    print(f"退出代码: {exit_code}")
    sys.exit(exit_code)
except Exception as e:
    print(f"执行错误: {e}")
    sys.exit(1)