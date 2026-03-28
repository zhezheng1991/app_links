#!/usr/bin/env python3
"""
简单的系统环境检查
"""

import platform
import sys
import os
import json
import multiprocessing
from datetime import datetime

def get_basic_system_info():
    """获取基本系统信息"""
    info = {}
    
    # 操作系统信息
    info['platform'] = platform.platform()
    info['system'] = platform.system()
    info['release'] = platform.release()
    info['version'] = platform.version()
    info['machine'] = platform.machine()
    info['processor'] = platform.processor()
    
    # Python信息
    info['python_version'] = platform.python_version()
    info['python_implementation'] = platform.python_implementation()
    info['python_compiler'] = platform.python_compiler()
    
    # 运行环境信息
    info['executable'] = sys.executable
    info['cwd'] = os.getcwd()
    info['cpu_count'] = multiprocessing.cpu_count()
    
    return info

def format_report(info):
    """格式化报告"""
    report = []
    report.append("=" * 60)
    report.append("系统环境检查报告")
    report.append("=" * 60)
    report.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append("")
    
    report.append("1. 操作系统信息")
    report.append("-" * 30)
    report.append(f"平台: {info['platform']}")
    report.append(f"系统: {info['system']}")
    report.append(f"版本: {info['release']}")
    report.append(f"架构: {info['machine']}")
    report.append(f"处理器: {info['processor']}")
    report.append("")
    
    report.append("2. Python信息")
    report.append("-" * 30)
    report.append(f"Python版本: {info['python_version']}")
    report.append(f"实现: {info['python_implementation']}")
    report.append(f"编译器: {info['python_compiler']}")
    report.append(f"可执行文件: {info['executable']}")
    report.append("")
    
    report.append("3. 系统资源")
    report.append("-" * 30)
    report.append(f"CPU核心数: {info['cpu_count']}")
    report.append(f"当前工作目录: {info['cwd']}")
    report.append("")
    
    report.append("=" * 60)
    return "\n".join(report)

# 执行检查
print("正在执行系统环境检查...")
info = get_basic_system_info()
report = format_report(info)

print(report)

# 保存报告
with open('/simple_system_report.txt', 'w') as f:
    f.write(report)

print("\n报告已保存到: /simple_system_report.txt")
print("\n检查完成！")