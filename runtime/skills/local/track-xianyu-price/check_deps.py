import sys

def check_playwright():
    try:
        import playwright
        print("✓ Playwright已安装")
        return True
    except ImportError:
        print("✗ Playwright未安装")
        return False

def check_playwright_api():
    try:
        from playwright.async_api import async_playwright
        print("✓ Playwright API可用")
        return True
    except ImportError as e:
        print(f"✗ Playwright API不可用: {e}")
        return False

def install_dependencies():
    print("正在安装依赖...")
    import subprocess
    try:
        # 安装playwright
        subprocess.check_call([sys.executable, "-m", "pip", "install", "playwright"])
        print("✓ Playwright安装成功")
        
        # 安装chromium
        subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
        print("✓ Chromium安装成功")
        
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ 依赖安装失败: {e}")
        return False

if __name__ == "__main__":
    print("检查依赖状态...")
    
    playwright_installed = check_playwright()
    playwright_api_available = check_playwright_api()
    
    if not playwright_installed or not playwright_api_available:
        print("\n需要安装依赖...")
        if install_dependencies():
            print("\n依赖安装完成，请重新运行检查")
        else:
            print("\n依赖安装失败")
    else:
        print("\n所有依赖已就绪，可以运行搜索脚本")