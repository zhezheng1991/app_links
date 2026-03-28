import sys
import subprocess

print("检查依赖状态...")

# 检查playwright是否已安装
try:
    import playwright
    print("✓ Playwright已安装")
except ImportError:
    print("✗ Playwright未安装")
    print("正在安装Playwright...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "playwright"])
        print("✓ Playwright安装成功")
    except:
        print("✗ Playwright安装失败")

# 检查chromium是否已安装
try:
    subprocess.run([sys.executable, "-m", "playwright", "install", "--dry-run", "chromium"], 
                   capture_output=True, check=True)
    print("✓ Chromium已安装")
except:
    print("✗ Chromium未安装")
    print("正在安装Chromium...")
    try:
        subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
        print("✓ Chromium安装成功")
    except:
        print("✗ Chromium安装失败")

print("\n依赖检查完成")