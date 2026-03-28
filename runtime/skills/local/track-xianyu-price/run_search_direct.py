import subprocess
import sys
import os

# 切换到脚本目录
os.chdir("/skills/local/track-xianyu-price")

print("正在运行闲鱼搜索脚本...")
try:
    result = subprocess.run([
        sys.executable, "./scripts/xianyu_search.py", 
        "--query", "16G DDR4 内存条", 
        "--max-results", "15"
    ], capture_output=True, text=True, timeout=60)
    
    print("=" * 50)
    print("搜索结果:")
    print("=" * 50)
    
    if result.stdout:
        print(result.stdout)
    
    if result.stderr:
        print("错误信息:")
        print(result.stderr)
        
except subprocess.TimeoutExpired:
    print("搜索超时，可能需要更多时间")
except Exception as e:
    print(f"运行脚本时出错: {e}")