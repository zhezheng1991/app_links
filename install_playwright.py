import subprocess
import sys

# 安装playwright依赖
print("安装playwright...")
result = subprocess.run([
    sys.executable, '-m', 'pip', 'install', 'playwright'
], capture_output=True, text=True)

print("安装输出:")
print(result.stdout)
if result.stderr:
    print("错误输出:")
    print(result.stderr)

# 安装浏览器
print("\n安装浏览器...")
result = subprocess.run([
    sys.executable, '-m', 'playwright', 'install', 'chromium'
], capture_output=True, text=True)

print("浏览器安装输出:")
print(result.stdout)
if result.stderr:
    print("错误输出:")
    print(result.stderr)