import subprocess
import sys
import os

# 切换到技能目录
os.chdir('/skills/local/track-xianyu-price')

# 运行搜索脚本
try:
    result = subprocess.run([
        sys.executable, './scripts/xianyu_search.py',
        '--query', '16G DDR4 内存条',
        '--max-results', '12'
    ], capture_output=True, text=True)
    
    print("STDOUT:")
    print(result.stdout)
    print("\nSTDERR:")
    print(result.stderr)
    print(f"\nReturn code: {result.returncode}")
    
except Exception as e:
    print(f"Error running script: {e}")