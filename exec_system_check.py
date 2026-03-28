#!/usr/bin/env python3

import platform
import sys
import os
import multiprocessing
from datetime import datetime

# 执行系统检查代码
code = """
# 系统环境检查报告
print("=" * 60)
print("系统环境检查报告")
print("=" * 60)
print(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print()

# 操作系统信息
print("1. 操作系统信息")
print("-" * 30)
print(f"平台: {platform.platform()}")
print(f"系统: {platform.system()}")
print(f"版本: {platform.release()}")
print(f"详细版本: {platform.version()}")
print(f"架构: {platform.machine()}")
print(f"处理器: {platform.processor()}")
print()

# Python信息
print("2. Python版本和运行时信息")
print("-" * 30)
print(f"Python版本: {platform.python_version()}")
print(f"实现: {platform.python_implementation()}")
print(f"编译器: {platform.python_compiler()}")
print(f"构建信息: {platform.python_build()}")
print(f"可执行文件: {sys.executable}")
print(f"安装路径: {sys.prefix}")
print()

# 系统资源
print("3. 系统资源")
print("-" * 30)
print(f"CPU核心数: {multiprocessing.cpu_count()}")
print(f"当前工作目录: {os.getcwd()}")
print()

# 环境变量
print("4. 重要环境变量")
print("-" * 30)
important_vars = ['PATH', 'HOME', 'USER', 'LANG', 'LC_ALL', 'PYTHONPATH']
for var in important_vars:
    if var in os.environ:
        print(f"{var}: {os.environ[var]}")
print()

print("=" * 60)
print("检查完成")
print("=" * 60)
"""

try:
    exec(code)
    
    # 保存报告
    with open('/exec_system_report.txt', 'w') as f:
        f.write("系统环境检查报告\n")
        f.write("=" * 60 + "\n")
        f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        f.write("1. 操作系统信息\n")
        f.write("-" * 30 + "\n")
        f.write(f"平台: {platform.platform()}\n")
        f.write(f"系统: {platform.system()}\n")
        f.write(f"版本: {platform.release()}\n")
        f.write(f"详细版本: {platform.version()}\n")
        f.write(f"架构: {platform.machine()}\n")
        f.write(f"处理器: {platform.processor()}\n\n")
        
        f.write("2. Python版本和运行时信息\n")
        f.write("-" * 30 + "\n")
        f.write(f"Python版本: {platform.python_version()}\n")
        f.write(f"实现: {platform.python_implementation()}\n")
        f.write(f"编译器: {platform.python_compiler()}\n")
        f.write(f"构建信息: {platform.python_build()}\n")
        f.write(f"可执行文件: {sys.executable}\n")
        f.write(f"安装路径: {sys.prefix}\n\n")
        
        f.write("3. 系统资源\n")
        f.write("-" * 30 + "\n")
        f.write(f"CPU核心数: {multiprocessing.cpu_count()}\n")
        f.write(f"当前工作目录: {os.getcwd()}\n\n")
        
        f.write("4. 重要环境变量\n")
        f.write("-" * 30 + "\n")
        for var in important_vars:
            if var in os.environ:
                f.write(f"{var}: {os.environ[var]}\n")
        f.write("\n" + "=" * 60 + "\n")
        f.write("检查完成\n")
        f.write("=" * 60 + "\n")
    
    print("报告已保存到: /exec_system_report.txt")
    
except Exception as e:
    print(f"执行过程中出错: {str(e)}")