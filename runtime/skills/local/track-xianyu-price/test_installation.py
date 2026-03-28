#!/usr/bin/env python3
import subprocess
import sys

def check_python_version():
    """检查Python版本"""
    try:
        result = subprocess.run([sys.executable, "--version"], capture_output=True, text=True)
        print(f"Python版本: {result.stdout.strip()}")
        return True
    except Exception as e:
        print(f"检查Python版本失败: {e}")
        return False

def check_playwright():
    """检查playwright是否安装"""
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "list"], capture_output=True, text=True)
        if "playwright" in result.stdout:
            print("✓ playwright已安装")
            return True
        else:
            print("✗ playwright未安装")
            return False
    except Exception as e:
        print(f"检查playwright失败: {e}")
        return False

def install_dependencies():
    """安装依赖"""
    print("正在安装依赖...")
    try:
        # 安装playwright
        subprocess.check_call([sys.executable, "-m", "pip", "install", "playwright"])
        print("✓ playwright安装成功")
        
        # 安装chromium
        subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
        print("✓ chromium安装成功")
        
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ 依赖安装失败: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("检查环境和依赖")
    print("=" * 50)
    
    # 检查Python版本
    check_python_version()
    
    # 检查playwright
    if not check_playwright():
        print("\n需要安装playwright...")
        if install_dependencies():
            print("\n依赖安装完成")
        else:
            print("\n依赖安装失败")