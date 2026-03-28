import subprocess
import sys
import os

print("尝试运行闲鱼搜索脚本...")

# 切换到脚本目录
os.chdir("/skills/local/track-xianyu-price")

# 直接运行搜索命令
cmd = [sys.executable, "./scripts/xianyu_search.py", "--query", "16G DDR4 内存条", "--max-results", "15"]

print(f"执行命令: {' '.join(cmd)}")

try:
    # 运行命令并捕获输出
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    
    # 输出结果
    print("\n" + "=" * 70)
    print("搜索结果:")
    print("=" * 70)
    
    if result.stdout:
        print(result.stdout)
    
    if result.stderr:
        print("\n错误输出:")
        print(result.stderr)
    
    print(f"\n进程返回码: {result.returncode}")
    
except subprocess.TimeoutExpired:
    print("搜索超时 (120秒)")
except FileNotFoundError:
    print("脚本文件不存在")
except Exception as e:
    print(f"运行失败: {e}")