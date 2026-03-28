#!/usr/bin/env python3

import platform
import sys
import os
import multiprocessing
from datetime import datetime

# 收集系统信息
system_info = {}

# 操作系统信息
system_info['platform'] = platform.platform()
system_info['system'] = platform.system()
system_info['release'] = platform.release()
system_info['version'] = platform.version()
system_info['machine'] = platform.machine()
system_info['processor'] = platform.processor()

# Python信息
system_info['python_version'] = platform.python_version()
system_info['python_implementation'] = platform.python_implementation()
system_info['python_compiler'] = platform.python_compiler()
system_info['python_build'] = platform.python_build()
system_info['executable'] = sys.executable
system_info['prefix'] = sys.prefix

# 系统资源
system_info['cpu_count'] = multiprocessing.cpu_count()
system_info['cwd'] = os.getcwd()

# 环境变量
system_info['env_path'] = os.environ.get('PATH', '')
system_info['env_home'] = os.environ.get('HOME', '')
system_info['env_user'] = os.environ.get('USER', '')
system_info['env_lang'] = os.environ.get('LANG', '')

# 生成报告
report = f"""
============================================================
系统环境检查报告
============================================================
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

1. 操作系统信息
------------------------------
平台: {system_info['platform']}
系统: {system_info['system']}
版本: {system_info['release']}
详细版本: {system_info['version']}
架构: {system_info['machine']}
处理器: {system_info['processor']}

2. Python版本和运行时信息
------------------------------
Python版本: {system_info['python_version']}
实现: {system_info['python_implementation']}
编译器: {system_info['python_compiler']}
构建信息: {system_info['python_build']}
可执行文件: {system_info['executable']}
安装路径: {system_info['prefix']}

3. 系统资源
------------------------------
CPU核心数: {system_info['cpu_count']}
当前工作目录: {system_info['cwd']}

4. 重要环境变量
------------------------------
PATH: {system_info['env_path']}
HOME: {system_info['env_home']}
USER: {system_info['env_user']}
LANG: {system_info['env_lang']}

============================================================
检查完成
============================================================
"""

print(report)

# 保存报告
with open('/system_info_report.txt', 'w') as f:
    f.write(report)

print("报告已保存到: /system_info_report.txt")