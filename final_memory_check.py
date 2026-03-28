#!/usr/bin/env python3

import psutil
import platform
from datetime import datetime

print("正在获取内存信息...\n")

try:
    # 获取系统信息
    system_info = {
        'platform': platform.platform(),
        'system': platform.system(),
        'release': platform.release(),
        'machine': platform.machine(),
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    # 获取虚拟内存信息
    virtual_mem = psutil.virtual_memory()
    
    # 计算GB单位
    total_gb = virtual_mem.total / (1024**3)
    available_gb = virtual_mem.available / (1024**3)
    used_gb = virtual_mem.used / (1024**3)
    free_gb = virtual_mem.free / (1024**3)
    
    # 获取交换内存信息
    swap_mem = psutil.swap_memory()
    swap_total_gb = swap_mem.total / (1024**3)
    swap_used_gb = swap_mem.used / (1024**3)
    
    # 生成详细报告
    report = f"""
内存信息详细报告
{'=' * 60}
生成时间: {system_info['timestamp']}
系统平台: {system_info['platform']}
操作系统: {system_info['system']} {system_info['release']}
系统架构: {system_info['machine']}

1. 虚拟内存信息
{'-' * 40}
总内存: {total_gb:.2f} GB ({virtual_mem.total:,} 字节)
可用内存: {available_gb:.2f} GB ({virtual_mem.available:,} 字节)
已使用内存: {used_gb:.2f} GB ({virtual_mem.used:,} 字节)
空闲内存: {free_gb:.2f} GB ({virtual_mem.free:,} 字节)
内存使用率: {virtual_mem.percent}%

2. 交换内存信息
{'-' * 40}
总交换空间: {swap_total_gb:.2f} GB
已使用交换空间: {swap_used_gb:.2f} GB
交换空间使用率: {swap_mem.percent}%

3. 内存状态分析
{'-' * 40}
"""
    
    # 添加状态评估
    percent = virtual_mem.percent
    if percent < 50:
        report += "内存状态: 良好 - 系统内存充足\n"
    elif percent < 75:
        report += "内存状态: 正常 - 内存使用适中\n"
    elif percent < 90:
        report += "内存状态: 警告 - 内存使用较高，建议监控\n"
    else:
        report += "内存状态: 严重 - 内存使用过高，可能需要优化\n"
    
    # 添加建议
    if swap_mem.percent > 50:
        report += "建议: 交换空间使用较高，考虑增加物理内存或优化应用程序\n"
    
    if percent > 80:
        report += "建议: 内存使用率较高，建议关闭不必要的应用程序或考虑增加内存\n"
    
    report += f"{'=' * 60}\n"
    
    # 输出报告
    print(report)
    
    # 保存报告到文件
    with open('/memory_report.txt', 'w') as f:
        f.write(report)
    print("报告已保存到: /memory_report.txt")
    
except Exception as e:
    print(f"获取内存信息时出错: {e}")