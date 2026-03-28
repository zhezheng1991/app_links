import subprocess

print("正在执行系统信息收集脚本...")
print("-" * 50)

# 直接执行脚本并显示原始输出
result = subprocess.run(
    ["python3", "/skills/local/get-mac-system-info/scripts/main.py"], 
    capture_output=True, 
    text=True
)

if result.returncode == 0:
    print("脚本执行成功，原始输出如下：")
    print(result.stdout)
else:
    print(f"脚本执行失败:")
    print(f"错误输出: {result.stderr}")