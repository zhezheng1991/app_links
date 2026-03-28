import subprocess
import sys

# 直接运行构建脚本
cmd = ["python", "/skills/local/trigger-jenkins-build/scripts/trigger_jenkins_build.py"]
print("Executing:", " ".join(cmd))
print("=" * 50)

result = subprocess.run(cmd, capture_output=True, text=True)

print("构建输出:")
print("-" * 30)
print(result.stdout)

if result.stderr:
    print("\n错误信息:")
    print("-" * 30)
    print(result.stderr)

print(f"\n返回代码: {result.returncode}")

sys.exit(result.returncode)