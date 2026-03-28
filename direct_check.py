#!/usr/bin/env python3
"""
直接检查系统环境
"""

import platform
import sys
import os
import subprocess
import json
from datetime import datetime

print("=" * 80)
print("直接系统环境检查")
print("=" * 80)
print(f"检查时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print()

# 1. 操作系统信息
print("1. 操作系统信息")
print("-" * 40)
print(f"平台: {platform.platform()}")
print(f"系统: {platform.system()}")
print(f"版本: {platform.release()}")
print(f"详细版本: {platform.version()}")
print(f"架构: {platform.machine()}")
print(f"处理器: {platform.processor()}")
print()

# 2. Python版本和运行时信息
print("2. Python版本和运行时信息")
print("-" * 40)
print(f"Python版本: {platform.python_version()}")
print(f"Python实现: {platform.python_implementation()}")
print(f"Python编译器: {platform.python_compiler()}")
print(f"Python构建: {platform.python_build()}")
print(f"可执行文件: {sys.executable}")
print(f"安装路径: {sys.prefix}")
print(f"基础安装路径: {getattr(sys, 'base_prefix', sys.prefix)}")
print()

# 3. 检查是否支持shell命令
print("3. Shell命令支持检查")
print("-" * 40)
print(f"OS名称: {os.name}")

# 测试subprocess
print("\n测试subprocess模块:")
try:
    result = subprocess.run(['echo', 'test_subprocess'], 
                          capture_output=True, 
                          text=True, 
                          timeout=2)
    print(f"  - 状态: 成功")
    print(f"  - 输出: {result.stdout.strip()}")
    print(f"  - 返回码: {result.returncode}")
    subprocess_works = True
except Exception as e:
    print(f"  - 状态: 失败 - {str(e)}")
    subprocess_works = False

# 测试os.system
print("\n测试os.system:")
try:
    if os.name == 'posix':
        return_code = os.system('echo test_os_system')
    else:
        return_code = os.system('echo test_os_system')
    print(f"  - 返回码: {return_code}")
    os_system_works = True
except Exception as e:
    print(f"  - 失败: {str(e)}")
    os_system_works = False

# 测试更复杂的命令
print("\n测试复杂命令:")
try:
    if os.name == 'posix':
        result = subprocess.run(['ls', '-la', '/'], 
                               capture_output=True, 
                               text=True, 
                               timeout=5)
        print(f"  - 命令: ls -la /")
        print(f"  - 状态: 成功")
        print(f"  - 输出行数: {len(result.stdout.strip().split('\\n'))}")
        complex_command_works = True
    elif os.name == 'nt':
        result = subprocess.run(['dir', '/'], 
                               capture_output=True, 
                               text=True, 
                               shell=True,
                               timeout=5)
        print(f"  - 命令: dir /")
        print(f"  - 状态: 成功")
        print(f"  - 输出行数: {len(result.stdout.strip().split('\\n'))}")
        complex_command_works = True
    else:
        print(f"  - 未知系统类型，跳过复杂命令测试")
        complex_command_works = False
except Exception as e:
    print(f"  - 失败: {str(e)}")
    complex_command_works = False

print()

# 4. 基本的系统信息
print("4. 基本系统信息")
print("-" * 40)
import multiprocessing
print(f"CPU核心数: {multiprocessing.cpu_count()}")

# 尝试获取内存信息
print("\n内存信息:")
try:
    if os.name == 'posix':
        # Linux/Unix系统
        import resource
        soft, hard = resource.getrlimit(resource.RLIMIT_AS)
        print(f"  - 内存限制 (soft): {soft}")
        print(f"  - 内存限制 (hard): {hard}")
    elif os.name == 'nt':
        # Windows系统
        import ctypes
        kernel32 = ctypes.windll.kernel32
        # Windows内存信息比较复杂，这里只简单显示
        print("  - Windows系统，需要特定API获取内存信息")
    else:
        print(f"  - 未知系统类型")
except Exception as e:
    print(f"  - 获取内存信息失败: {str(e)}")

print()

# 5. 当前工作目录和环境
print("5. 当前工作目录和环境")
print("-" * 40)
print(f"当前工作目录: {os.getcwd()}")
print(f"\nPython路径 (前5个):")
for i, path in enumerate(sys.path[:5]):
    print(f"  {i+1}. {path}")

print(f"\n重要环境变量:")
important_vars = ['PATH', 'HOME', 'USER', 'LANG', 'SHELL', 'TERM', 'PWD']
for var in important_vars:
    if var in os.environ:
        print(f"  {var}: {os.environ[var]}")

print()

# 6. 总结
print("6. 检查总结")
print("-" * 40)
print(f"操作系统类型: {platform.system()}")
print(f"Python版本: {platform.python_version()}")
print(f"Shell支持状态:")
print(f"  - subprocess: {'✓ 可用' if subprocess_works else '✗ 不可用'}")
print(f"  - os.system: {'✓ 可用' if os_system_works else '✗ 不可用'}")
print(f"  - 复杂命令: {'✓ 可用' if complex_command_works else '✗ 不可用'}")

if subprocess_works and os_system_works:
    print(f"\n✅ 当前环境支持执行shell命令")
else:
    print(f"\n⚠️  当前环境shell命令支持有限")

print()
print("=" * 80)
print("检查完成")
print("=" * 80)