import sys
import os

# 切换到技能目录
os.chdir('/skills/local/trigger-jenkins-build')

# 添加脚本路径
sys.path.insert(0, 'scripts')

# 导入并运行
import trigger_jenkins_build

print("开始执行 Jenkins Nova 项目 Mac 包构建...")
print("=" * 60)

# 设置命令行参数为空（使用默认配置）
sys.argv = ['trigger_jenkins_build.py']

try:
    exit_code = trigger_jenkins_build.main()
    print(f"\n构建完成，退出代码: {exit_code}")
    sys.exit(exit_code)
except Exception as e:
    print(f"执行错误: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)