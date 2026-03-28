#!/usr/bin/env python3
"""
测试Playwright是否可用
"""
import sys

def test_playwright():
    """测试Playwright"""
    print("测试Playwright可用性...")
    
    try:
        # 测试基本导入
        import playwright
        print("✓ 成功导入playwright包")
        
        # 测试async_api
        from playwright.async_api import async_playwright
        print("✓ 成功导入playwright.async_api")
        
        print("\n所有Playwright组件可用")
        return True
        
    except ImportError as e:
        print(f"✗ 导入失败: {e}")
        return False
    except Exception as e:
        print(f"✗ 其他错误: {e}")
        return False

def install_playwright():
    """安装Playwright"""
    print("\n正在安装Playwright...")
    import subprocess
    
    try:
        # 安装playwright
        subprocess.check_call([sys.executable, "-m", "pip", "install", "playwright"])
        print("✓ playwright安装成功")
        
        # 安装chromium
        subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
        print("✓ chromium安装成功")
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"✗ 安装失败: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("Playwright环境测试")
    print("=" * 50)
    
    if not test_playwright():
        print("\n需要安装Playwright...")
        if install_playwright():
            print("\n安装完成，请重新运行测试")
        else:
            print("\n安装失败")