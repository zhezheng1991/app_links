import subprocess
import sys
import os

os.chdir('/skills/local/track-xianyu-price')

print("尝试直接运行闲鱼搜索脚本...")

try:
    result = subprocess.run([
        sys.executable, './scripts/xianyu_search.py',
        '--query', '16G DDR4 内存条',
        '--max-results', '15'
    ], capture_output=True, text=True)
    
    print("=== STDOUT ===")
    print(result.stdout)
    print("\n=== STDERR ===")
    print(result.stderr)
    print(f"\n=== 返回码: {result.returncode} ===")
    
except Exception as e:
    print(f"运行脚本时出错: {e}")
    import traceback
    traceback.print_exc()