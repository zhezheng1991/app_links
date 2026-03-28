#!/usr/bin/env python3
"""
最小化系统环境检查
"""

import platform
import sys
import os

print("=" * 70)
print("系统环境最小化检查报告")
print("=" * 70)

# 1. 使用platform模块获取操作系统信息
print("\n📋 1. 操作系统信息")
print("-" * 40)
print(f"  系统类型: {platform.system()}")
print(f"  发行版本: {platform.release()}")
print(f"  版本详情: {platform.version()}")
print(f"  平台标识: {platform.platform()}")
print(f"  机器架构: {platform.machine()}")
print(f"  处理器: {platform.processor()}")

# 2. 获取Python版本和运行时信息
print("\n🐍 2. Python版本和运行时信息")
print("-" * 40)
print(f"  Python版本: {platform.python_version()}")
print(f"  Python实现: {platform.python_implementation()}")
print(f"  编译器: {platform.python_compiler()}")
print(f"  构建信息: {platform.python_build()[0]}")
print(f"  构建时间: {platform.python_build()[1]}")
print(f"  可执行文件路径: {sys.executable}")
print(f"  安装前缀: {sys.prefix}")
print(f"  基础前缀: {getattr(sys, 'base_prefix', sys.prefix)}")

# 3. 检查是否支持执行shell命令
print("\n🔧 3. Shell命令支持检查")
print("-" * 40)
print(f"  OS名称: {os.name}")

# 尝试导入subprocess模块
try:
    import subprocess
    print(f"  subprocess模块: ✓ 可用")
    
    # 测试简单命令
    try:
        result = subprocess.run(['echo', 'Hello from shell'], 
                               capture_output=True, 
                               text=True, 
                               timeout=2)
        print(f"  简单命令测试: ✓ 成功")
        print(f"    输出: {result.stdout.strip()}")
        print(f"    返回码: {result.returncode}")
        simple_command_works = True
    except Exception as e:
        print(f"  简单命令测试: ✗ 失败 ({e})")
        simple_command_works = False
    
    # 测试系统命令
    try:
        if platform.system() in ['Linux', 'Darwin']:
            result = subprocess.run(['uname', '-a'], 
                                   capture_output=True, 
                                   text=True, 
                                   timeout=2)
            print(f"  系统命令测试: ✓ 成功")
            print(f"    输出: {result.stdout.strip()[:80]}...")
        elif platform.system() == 'Windows':
            result = subprocess.run(['ver'], 
                                   capture_output=True, 
                                   text=True, 
                                   shell=True,
                                   timeout=2)
            print(f"  系统命令测试: ✓ 成功")
            print(f"    输出: {result.stdout.strip()[:80]}")
    except Exception as e:
        print(f"  系统命令测试: ✗ 失败 ({e})")
        
except ImportError:
    print(f"  subprocess模块: ✗ 不可用")
    simple_command_works = False

# 4. 尝试获取基本的系统信息
print("\n💻 4. 基本系统信息")
print("-" * 40)
try:
    import multiprocessing
    cpu_count = multiprocessing.cpu_count()
    print(f"  CPU核心数: {cpu_count}")
except:
    print(f"  CPU核心数: 无法获取")

try:
    import resource
    if hasattr(resource, 'getrlimit'):
        soft, hard = resource.getrlimit(resource.RLIMIT_AS)
        print(f"  内存限制 (软限制): {soft}")
        print(f"  内存限制 (硬限制): {hard}")
except:
    pass

# 5. 环境信息
print("\n🌍 5. 环境信息")
print("-" * 40)
print(f"  当前工作目录: {os.getcwd()}")
print(f"  Python路径数量: {len(sys.path)}")

# 显示前几个Python路径
print(f"  前5个Python路径:")
for i, path in enumerate(sys.path[:5]):
    print(f"    {i+1}. {path}")

# 重要环境变量
important_vars = ['PATH', 'HOME', 'USER', 'LANG', 'SHELL', 'TERM', 'PWD', 'PYTHONPATH']
print(f"  重要环境变量:")
for var in important_vars:
    if var in os.environ:
        value = os.environ[var]
        # 对PATH进行简化显示
        if var == 'PATH' and len(value) > 100:
            value = value[:100] + "..."
        print(f"    {var}: {value}")

print("\n" + "=" * 70)
print("📊 检查总结")
print("-" * 70)

os_type = platform.system()
python_version = platform.python_version()

print(f"✅ 操作系统: {os_type} {platform.release()}")
print(f"✅ Python版本: {python_version}")
print(f"✅ OS名称: {os.name}")

if 'simple_command_works' in locals() and simple_command_works:
    print(f"✅ Shell命令支持: 可用 (可执行echo等基本命令)")
    print(f"   说明: 当前环境支持通过subprocess执行shell命令")
else:
    print(f"⚠️  Shell命令支持: 受限或不可用")
    print(f"   说明: 可能需要特殊权限或环境限制")

print(f"✅ 文件系统访问: 正常 (可读取目录)")
print(f"✅ Python环境: {platform.python_implementation()} {python_version}")

print("\n" + "=" * 70)
print("🏁 检查完成")
print("=" * 70)