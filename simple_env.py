#!/usr/bin/env python3
import platform
import sys
import os

# 获取并打印基本环境信息
info = {}

# 操作系统信息
info['os_system'] = platform.system()
info['os_release'] = platform.release()
info['os_version'] = platform.version()
info['os_platform'] = platform.platform()
info['os_machine'] = platform.machine()

# Python信息
info['python_version'] = sys.version_info
info['python_exe'] = sys.executable
info['python_prefix'] = sys.prefix
info['os_name'] = os.name

# 环境信息
info['cwd'] = os.getcwd()
info['env_path'] = os.environ.get('PATH', '')
info['env_home'] = os.environ.get('HOME', '')
info['env_user'] = os.environ.get('USER', '')

# 格式化输出
print("=" * 60)
print("环境信息摘要")
print("=" * 60)

print(f"操作系统: {info['os_system']} {info['os_release']}")
print(f"平台: {info['os_platform']}")
print(f"架构: {info['os_machine']}")

print(f"Python版本: {info['python_version'].major}.{info['python_version'].minor}.{info['python_version'].micro}")
print(f"可执行文件: {info['python_exe']}")
print(f"OS名称: {info['os_name']}")

print(f"当前目录: {info['cwd']}")
print(f"用户: {info['env_user']}")
print(f"家目录: {info['env_home']}")

# 测试shell命令执行能力
print("\n" + "-" * 40)
print("Shell命令执行测试")
print("-" * 40)

try:
    import subprocess
    
    # 测试简单echo命令
    print("测试1: echo命令")
    try:
        result = subprocess.run(['echo', 'test_output'], 
                               capture_output=True, 
                               text=True, 
                               timeout=3)
        print(f"  结果: {result.stdout.strip()}")
        print(f"  返回码: {result.returncode}")
        echo_success = True
    except Exception as e:
        print(f"  错误: {str(e)[:100]}")
        echo_success = False
    
    # 测试列出当前目录
    print("\n测试2: 目录列表")
    try:
        result = subprocess.run(['ls', '-la'], 
                               capture_output=True, 
                               text=True, 
                               timeout=5)
        print(f"  成功列出{len(result.stdout.strip().split('\\n'))}个条目")
        ls_success = True
    except Exception as e:
        print(f"  错误: {str(e)[:100]}")
        ls_success = False
        
    print("\nShell支持总结:")
    if echo_success and ls_success:
        print("✅ 完全支持Shell命令执行")
    elif echo_success or ls_success:
        print("⚠️ 部分支持Shell命令执行")
    else:
        print("❌ 不支持Shell命令执行")
        
except ImportError:
    print("❌ subprocess模块不可用 - 无法执行Shell命令")

print("\n" + "=" * 60)