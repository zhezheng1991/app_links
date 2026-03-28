import subprocess
import sys

print("🔧 开始执行 Jenkins 构建脚本测试...")

# 执行构建脚本
cmd = [sys.executable, "/skills/local/trigger-jenkins-build/scripts/trigger_jenkins_build.py"]

print(f"执行命令: {' '.join(cmd)}")
print("-" * 50)

result = subprocess.run(cmd, capture_output=True, text=True)

print("输出结果:")
print(result.stdout)

if result.stderr:
    print("错误信息:")
    print(result.stderr)

print(f"返回码: {result.returncode}")

# 返回结果
sys.exit(result.returncode)