#!/usr/bin/env python3
"""
简单的环境检查脚本
"""
import sys
import os

print("=" * 50)
print("简单环境检查")
print("=" * 50)

# 检查Python版本
print(f"Python版本: {sys.version}")

# 检查当前目录
print(f"当前工作目录: {os.getcwd()}")

# 检查脚本目录是否存在
script_path = "/skills/local/track-xianyu-price/scripts/xianyu_search.py"
if os.path.exists(script_path):
    print(f"✓ 搜索脚本存在: {script_path}")
else:
    print(f"✗ 搜索脚本不存在: {script_path}")

# 尝试导入playwright
try:
    import playwright
    print("✓ playwright已安装")
    
    # 检查async_api
    from playwright.async_api import async_playwright
    print("✓ playwright.async_api可用")
    
except ImportError as e:
    print(f"✗ playwright导入失败: {e}")
    
print("\n环境检查完成")