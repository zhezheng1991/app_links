import subprocess
import sys

print("正在执行闲鱼搜索...")
try:
    # 切换到脚本目录
    import os
    os.chdir("/skills/local/track-xianyu-price")
    
    # 运行搜索脚本
    result = subprocess.run([
        sys.executable, "./scripts/xianyu_search.py", 
        "--query", "16G DDR4 内存条", 
        "--max-results", "15"
    ], capture_output=True, text=True, timeout=120)
    
    print("\n" + "=" * 60)
    print("闲鱼搜索16G DDR4内存条价格结果")
    print("=" * 60)
    
    if result.stdout:
        print(result.stdout)
    
    if result.stderr:
        print("\n警告/错误信息:")
        print(result.stderr)
        
except Exception as e:
    print(f"运行搜索时出错: {e}")