import sys
import subprocess
import os

print("测试依赖环境...")

# 检查Python版本
print(f"Python版本: {sys.version}")

# 检查pip是否可用
try:
    result = subprocess.run([sys.executable, "-m", "pip", "--version"], capture_output=True, text=True)
    print(f"pip版本: {result.stdout.strip()}")
except:
    print("pip不可用")

# 检查当前目录
print(f"当前工作目录: {os.getcwd()}")

# 检查脚本是否存在
script_path = "/skills/local/track-xianyu-price/scripts/xianyu_search.py"
if os.path.exists(script_path):
    print(f"✓ 搜索脚本存在: {script_path}")
else:
    print(f"✗ 搜索脚本不存在: {script_path}")

print("\n尝试直接运行搜索脚本...")

try:
    os.chdir("/skills/local/track-xianyu-price")
    result = subprocess.run([
        sys.executable, "./scripts/xianyu_search.py", 
        "--query", "16G DDR4 内存条", 
        "--max-results", "15"
    ], capture_output=True, text=True, timeout=60)
    
    print("=" * 50)
    print("STDOUT:")
    print("=" * 50)
    print(result.stdout if result.stdout else "(无输出)")
    
    print("\n" + "=" * 50)
    print("STDERR:")
    print("=" * 50)
    print(result.stderr if result.stderr else "(无错误)")
    
    print(f"\n返回码: {result.returncode}")
    
except subprocess.TimeoutExpired:
    print("脚本运行超时")
except Exception as e:
    print(f"运行脚本时出错: {e}")