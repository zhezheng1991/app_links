import sys
import os
import subprocess

print("开始执行闲鱼搜索脚本...")

# 切换到脚本目录
os.chdir("/skills/local/track-xianyu-price")

# 检查并安装依赖
def install_deps():
    print("检查依赖...")
    try:
        import playwright
        print("✓ Playwright已安装")
    except ImportError:
        print("安装Playwright...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "playwright"])
        print("✓ Playwright安装完成")
    
    print("检查Chromium...")
    result = subprocess.run([sys.executable, "-m", "playwright", "install", "--dry-run", "chromium"], 
                          capture_output=True)
    if result.returncode != 0:
        print("安装Chromium...")
        subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
        print("✓ Chromium安装完成")
    else:
        print("✓ Chromium已安装")

# 安装依赖
install_deps()

print("\n开始执行搜索...")

# 执行搜索脚本
cmd = [sys.executable, "./scripts/xianyu_search.py", "--query", "16G DDR4 内存条", "--max-results", "15"]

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
    import traceback
    traceback.print_exc()