import sys
import os

# 切换到脚本目录
os.chdir("/skills/local/track-xianyu-price")

# 直接执行搜索命令
cmd = [sys.executable, "./scripts/xianyu_search.py", "--query", "16G DDR4 内存条", "--max-results", "15"]

print("正在执行闲鱼搜索...")
print(f"命令: {' '.join(cmd)}")

import subprocess
try:
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    
    print("\n" + "=" * 70)
    print("闲鱼搜索16G DDR4内存条价格结果")
    print("=" * 70)
    
    if result.stdout:
        print(result.stdout)
    else:
        print("没有输出结果")
    
    if result.stderr:
        print("\n警告/错误信息:")
        print(result.stderr)
        
    print(f"\n返回码: {result.returncode}")
    
except subprocess.TimeoutExpired:
    print("搜索超时 (180秒)")
except Exception as e:
    print(f"运行搜索时出错: {e}")
    print(f"错误类型: {type(e).__name__}")