#!/usr/bin/env python3

import psutil
import platform
from datetime import datetime

# 直接执行内存检查
print("内存信息详细报告")
print("=" * 60)
print(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print(f"系统平台: {platform.platform()}")
print(f"操作系统: {platform.system()}")
print(f"系统架构: {platform.machine()}")
print()

try:
    # 获取虚拟内存信息
    mem = psutil.virtual_memory()
    
    print("虚拟内存信息:")
    print("-" * 40)
    
    # 转换为GB
    total_gb = mem.total / (1024**3)
    available_gb = mem.available / (1024**3)
    used_gb = mem.used / (1024**3)
    free_gb = mem.free / (1024**3)
    
    print(f"总内存: {total_gb:.2f} GB")
    print(f"可用内存: {available_gb:.2f} GB")
    print(f"已使用内存: {used_gb:.2f} GB")
    print(f"空闲内存: {free_gb:.2f} GB")
    print(f"内存使用率: {mem.percent}%")
    
    # 获取交换内存信息
    swap = psutil.swap_memory()
    
    print()
    print("交换内存信息:")
    print("-" * 40)
    
    swap_total_gb = swap.total / (1024**3)
    swap_used_gb = swap.used / (1024**3)
    
    if swap_total_gb > 0:
        print(f"总交换空间: {swap_total_gb:.2f} GB")
        print(f"已使用交换空间: {swap_used_gb:.2f} GB")
        print(f"交换空间使用率: {swap.percent}%")
    else:
        print("交换空间: 未启用或不可用")
    
    print()
    print("内存状态评估:")
    print("-" * 40)
    
    # 评估内存状态
    if mem.percent < 50:
        print("状态: 良好 - 内存充足")
    elif mem.percent < 75:
        print("状态: 正常 - 内存使用适中")
    elif mem.percent < 90:
        print("状态: 警告 - 内存使用较高")
    else:
        print("状态: 严重 - 内存使用过高")
    
    print("=" * 60)
    
except Exception as e:
    print(f"获取内存信息时出错: {e}")