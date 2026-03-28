import subprocess
import sys

# 执行检查脚本
try:
    print("开始执行系统环境检查...")
    print("-" * 60)
    
    # 使用当前Python解释器执行脚本
    process = subprocess.Popen(
        [sys.executable, "/direct_check.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    stdout, stderr = process.communicate(timeout=30)
    
    print(stdout)
    
    if stderr:
        print("错误输出:")
        print(stderr)
    
    print(f"返回码: {process.returncode}")
    
except subprocess.TimeoutExpired:
    print("执行超时！")
    process.kill()
except Exception as e:
    print(f"执行出错: {str(e)}")