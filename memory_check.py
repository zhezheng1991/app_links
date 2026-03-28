#!/usr/bin/env python3
"""
内存信息检查脚本
专门用于获取详细的内存使用情况
"""

import psutil
import platform
from datetime import datetime

def get_memory_info():
    """获取详细的内存信息"""
    memory_info = {}
    
    try:
        # 虚拟内存信息
        virtual_mem = psutil.virtual_memory()
        memory_info['total'] = virtual_mem.total
        memory_info['available'] = virtual_mem.available
        memory_info['used'] = virtual_mem.used
        memory_info['free'] = virtual_mem.free
        memory_info['percent'] = virtual_mem.percent
        memory_info['active'] = getattr(virtual_mem, 'active', None)
        memory_info['inactive'] = getattr(virtual_mem, 'inactive', None)
        memory_info['buffers'] = getattr(virtual_mem, 'buffers', None)
        memory_info['cached'] = getattr(virtual_mem, 'cached', None)
        memory_info['shared'] = getattr(virtual_mem, 'shared', None)
        
        # 交换内存信息
        swap_mem = psutil.swap_memory()
        memory_info['swap_total'] = swap_mem.total
        memory_info['swap_used'] = swap_mem.used
        memory_info['swap_free'] = swap_mem.free
        memory_info['swap_percent'] = swap_mem.percent
        memory_info['swap_sin'] = swap_mem.sin
        memory_info['swap_sout'] = swap_mem.sout
        
        # 系统信息
        memory_info['platform'] = platform.platform()
        memory_info['system'] = platform.system()
        memory_info['architecture'] = platform.machine()
        
        # 内存使用率趋势（最近5次采样）
        memory_info['memory_history'] = []
        for _ in range(5):
            mem = psutil.virtual_memory()
            memory_info['memory_history'].append({
                'timestamp': datetime.now().strftime('%H:%M:%S'),
                'percent': mem.percent,
                'available': mem.available
            })
            
    except Exception as e:
        memory_info['error'] = str(e)
        
    return memory_info

def format_memory_report(memory_info):
    """格式化内存报告"""
    report = []
    
    report.append("=" * 80)
    report.append("内存信息详细报告")
    report.append("=" * 80)
    report.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"系统平台: {memory_info.get('platform', 'N/A')}")
    report.append(f"操作系统: {memory_info.get('system', 'N/A')}")
    report.append(f"系统架构: {memory_info.get('architecture', 'N/A')}")
    report.append("")
    
    # 虚拟内存信息
    report.append("1. 虚拟内存信息")
    report.append("-" * 40)
    
    total_gb = memory_info.get('total', 0) / (1024**3)
    available_gb = memory_info.get('available', 0) / (1024**3)
    used_gb = memory_info.get('used', 0) / (1024**3)
    free_gb = memory_info.get('free', 0) / (1024**3)
    
    report.append(f"总内存: {total_gb:.2f} GB ({memory_info.get('total', 0):,} 字节)")
    report.append(f"可用内存: {available_gb:.2f} GB ({memory_info.get('available', 0):,} 字节)")
    report.append(f"已使用内存: {used_gb:.2f} GB ({memory_info.get('used', 0):,} 字节)")
    report.append(f"空闲内存: {free_gb:.2f} GB ({memory_info.get('free', 0):,} 字节)")
    report.append(f"内存使用率: {memory_info.get('percent', 'N/A')}%")
    
    # 详细内存统计（如果可用）
    if memory_info.get('active'):
        active_gb = memory_info['active'] / (1024**3)
        report.append(f"活跃内存: {active_gb:.2f} GB")
    if memory_info.get('inactive'):
        inactive_gb = memory_info['inactive'] / (1024**3)
        report.append(f"非活跃内存: {inactive_gb:.2f} GB")
    if memory_info.get('buffers'):
        buffers_gb = memory_info['buffers'] / (1024**3)
        report.append(f"缓冲区内存: {buffers_gb:.2f} GB")
    if memory_info.get('cached'):
        cached_gb = memory_info['cached'] / (1024**3)
        report.append(f"缓存内存: {cached_gb:.2f} GB")
    if memory_info.get('shared'):
        shared_gb = memory_info['shared'] / (1024**3)
        report.append(f"共享内存: {shared_gb:.2f} GB")
    
    report.append("")
    
    # 交换内存信息
    report.append("2. 交换内存信息")
    report.append("-" * 40)
    
    swap_total_gb = memory_info.get('swap_total', 0) / (1024**3)
    swap_used_gb = memory_info.get('swap_used', 0) / (1024**3)
    swap_free_gb = memory_info.get('swap_free', 0) / (1024**3)
    
    if swap_total_gb > 0:
        report.append(f"总交换空间: {swap_total_gb:.2f} GB")
        report.append(f"已使用交换空间: {swap_used_gb:.2f} GB")
        report.append(f"空闲交换空间: {swap_free_gb:.2f} GB")
        report.append(f"交换空间使用率: {memory_info.get('swap_percent', 'N/A')}%")
        report.append(f"换入页面数: {memory_info.get('swap_sin', 'N/A')}")
        report.append(f"换出页面数: {memory_info.get('swap_sout', 'N/A')}")
    else:
        report.append("交换空间: 未启用或不可用")
    
    report.append("")
    
    # 内存使用趋势
    report.append("3. 内存使用趋势（最近5次采样）")
    report.append("-" * 40)
    
    history = memory_info.get('memory_history', [])
    for i, sample in enumerate(history, 1):
        available_gb_sample = sample.get('available', 0) / (1024**3)
        report.append(f"采样 {i} [{sample.get('timestamp', 'N/A')}]: "
                     f"使用率 {sample.get('percent', 'N/A')}%, "
                     f"可用内存 {available_gb_sample:.2f} GB")
    
    report.append("")
    
    # 内存使用分析
    report.append("4. 内存使用分析")
    report.append("-" * 40)
    
    percent = memory_info.get('percent', 0)
    if percent < 50:
        report.append("内存状态: 良好 - 系统内存充足")
    elif percent < 75:
        report.append("内存状态: 正常 - 内存使用适中")
    elif percent < 90:
        report.append("内存状态: 警告 - 内存使用较高，建议监控")
    else:
        report.append("内存状态: 严重 - 内存使用过高，可能需要优化")
    
    # 内存使用建议
    if memory_info.get('swap_percent', 0) > 50:
        report.append("建议: 交换空间使用较高，考虑增加物理内存或优化应用程序")
    
    if percent > 80:
        report.append("建议: 内存使用率较高，建议关闭不必要的应用程序或考虑增加内存")
    
    report.append("=" * 80)
    
    return "\n".join(report)

if __name__ == "__main__":
    print("正在获取内存信息...")
    memory_info = get_memory_info()
    
    if 'error' in memory_info:
        print(f"获取内存信息时出错: {memory_info['error']}")
    else:
        report = format_memory_report(memory_info)
        print(report)
        
        # 保存报告到文件
        with open('/memory_report.txt', 'w') as f:
            f.write(report)
        print("\n报告已保存到: /memory_report.txt")