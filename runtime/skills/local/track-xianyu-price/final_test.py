#!/usr/bin/env python3
"""
最终测试脚本 - 检查环境并尝试运行搜索
"""
import subprocess
import sys
import os

def check_environment():
    """检查环境"""
    print("=" * 60)
    print("环境检查")
    print("=" * 60)
    
    # 检查Python版本
    try:
        result = subprocess.run([sys.executable, "--version"], capture_output=True, text=True)
        print(f"✓ Python版本: {result.stdout.strip()}")
    except Exception as e:
        print(f"✗ 检查Python版本失败: {e}")
        return False
    
    # 检查playwright
    try:
        result = subprocess.run([sys.executable, "-c", "import playwright; print('✓ Playwright可用')"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ Playwright已安装")
        else:
            print("✗ Playwright未安装")
            return False
    except Exception as e:
        print(f"✗ 检查Playwright失败: {e}")
        return False
    
    # 检查playwright API
    try:
        result = subprocess.run([sys.executable, "-c", "from playwright.async_api import async_playwright; print('✓ Playwright API可用')"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ Playwright API可用")
        else:
            print("✗ Playwright API不可用")
            return False
    except Exception as e:
        print(f"✗ 检查Playwright API失败: {e}")
        return False
    
    return True

def run_search():
    """运行搜索"""
    print("\n" + "=" * 60)
    print("运行闲鱼搜索")
    print("=" * 60)
    
    # 切换到脚本目录
    os.chdir("/skills/local/track-xianyu-price")
    
    try:
        # 运行搜索脚本
        result = subprocess.run([
            sys.executable, "./scripts/xianyu_search.py",
            "--query", "16G DDR4 内存条",
            "--max-results", "15"
        ], capture_output=True, text=True, timeout=120)
        
        print("\n=== 搜索结果输出 ===")
        if result.stdout:
            print(result.stdout)
        
        if result.stderr:
            print("\n=== 错误/警告信息 ===")
            print(result.stderr)
            
        print(f"\n=== 执行状态: {'成功' if result.returncode == 0 else '失败'} (返回码: {result.returncode}) ===")
        
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print("\n✗ 搜索超时，可能需要更多时间")
        return False
    except Exception as e:
        print(f"\n✗ 运行脚本时出错: {e}")
        return False

def main():
    """主函数"""
    # 检查环境
    if not check_environment():
        print("\n环境检查失败，需要安装依赖")
        return
    
    # 运行搜索
    success = run_search()
    
    if success:
        print("\n✓ 搜索执行成功")
    else:
        print("\n✗ 搜索执行失败")

if __name__ == "__main__":
    main()