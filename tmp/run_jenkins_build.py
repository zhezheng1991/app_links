#!/usr/bin/env python3
import subprocess
import sys

# 运行 Jenkins 构建脚本
result = subprocess.run(
    ["python3", "/skills/local/trigger-jenkins-build/scripts/trigger_jenkins_build.py"],
    capture_output=True,
    text=True
)

print("=== Jenkins 构建执行结果 ===")
print("标准输出:")
print(result.stdout)
print("\n错误输出:")
print(result.stderr)
print(f"\n返回码: {result.returncode}")

# 返回结果
sys.exit(result.returncode)