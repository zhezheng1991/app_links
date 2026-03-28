#!/usr/bin/env python3
import subprocess
import sys

print("执行系统环境检查脚本...")
print("=" * 60)

# 直接运行脚本
result = subprocess.run(
    [sys.executable, "/check_system_env.py"],
    capture_output=True,
    text=True
)

print("脚本输出:")
print(result.stdout)

if result.stderr:
    print("错误输出:")
    print(result.stderr)

print(f"返回码: {result.returncode}")

# 如果成功，读取报告文件
if result.returncode == 0:
    try:
        with open('/system_env_report.txt', 'r') as f:
            report = f.read()
            print("\n生成的报告文件内容:")
            print("=" * 60)
            print(report)
    except FileNotFoundError:
        print("报告文件未找到")