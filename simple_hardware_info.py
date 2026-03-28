#!/usr/bin/env python3

import platform
import multiprocessing
import sys
import os

def get_basic_hardware_info():
    """获取基本的硬件信息"""
    
    print("=== 本地设备硬件信息 ===")
    print()
    
    # CPU信息
    print("1. CPU信息:")
    print(f"   处理器: {platform.processor()}")
    print(f"   架构: {platform.machine()}")
    print(f"   CPU核心数: {multiprocessing.cpu_count()}")
    print()
    
    # 操作系统信息
    print("2. 操作系统信息:")
    print(f"   系统平台: {platform.platform()}")
    print(f"   系统类型: {platform.system()}")
    print(f"   系统版本: {platform.release()}")
    print(f"   详细版本: {platform.version()}")
    print()
    
    # Python环境
    print("3. Python环境信息:")
    print(f"   Python版本: {platform.python_version()}")
    print(f"   Python实现: {platform.python_implementation()}")
    print(f"   架构位数: {platform.architecture()[0]}")
    print()
    
    # 其他信息
    print("4. 其他信息:")
    print(f"   主机名: {platform.node()}")
    print(f"   当前工作目录: {os.getcwd()}")
    print(f"   Python可执行文件: {sys.executable}")

if __name__ == "__main__":
    get_basic_hardware_info()