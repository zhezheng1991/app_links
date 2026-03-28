#!/usr/bin/env python3

import psutil
import platform
from datetime import datetime

def get_detailed_memory_report():
    """获取详细的内存报告"""
    
    print("=" * 80)
    print("内存信息详细报告")
    print("=" * 80)
    print(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"系统平台: {platform.platform()}")
    print(f"操作系统: {platform.system()}")
    print(f"系统架构: {platform.machine()}")
    print()
    
    try:
        # 虚拟内存信息
        virtual_mem = psutil.virtual_memory()
        print("1. 虚拟内存信息")
        print("-" * 40)
        
        total_gb = virtual_mem.total / (1024**3)
        available_gb = virtual_mem.available / (1024**3)
        used_gb = virtual_mem.used / (1024**3)
        free_gb = virtual_mem.free / (1024**3)
        
        print(f"总内存: {total_gb:.2f} GB ({virtual_mem.total:,} 字节)")
        print(f"可用内存: {available_gb:.2f} GB ({virtual_mem.available:,} 字节)")
        print(f"已使用内存: {used_gb:.2f} GB ({virtual_mem.used:,} 字节)")
        print(f"空闲内存: {free_gb:.2f} GB ({virtual_mem.free:,} 字节)")
        print(f"内存使用率: {virtual_mem.percent}%")
        
        # 详细内存统计
        if hasattr(virtual_mem, 'active'):
            active_gb = virtual_mem.active / (1024**3)
            print(f"活跃内存: {active_gb:.2f} GB")
        if hasattr(virtual_mem, 'inactive'):
            inactive_gb = virtual_mem.inactive / (1024**3)
            print(f"非活跃内存: {inactive_gb:.2f} GB")
        if hasattr(virtual_mem, 'buffers'):
            buffers_gb = virtual_mem.buffers / (1024**3)
            print(f"缓冲区内存: {buffers_gb:.2f} GB")
        if hasattr(virtual_mem, 'cached'):
            cached_gb = virtual_mem.cached / (1024**3)
            print(f"缓存内存: {cached_gb:.2f} GB")
        if hasattr(virtual_mem, 'shared'):
            shared_gb = virtual_mem.shared / (1024**3)
            print(f"共享内存: {shared_gb:.2f} GB")
        
        print()
        
        # 交换内存信息
        swap_mem = psutil.swap_memory()
        print("2. 交换内存信息")
        print("-" * 40)
        
        swap_total_gb = swap_mem.total / (1024**3)
        swap_used_gb = swap_mem.used / (1024**3)
        swap_free_gb = swap_mem.free / (1024**3)
        
        if swap_total_gb > 0:
            print(f"总交换空间: {swap_total_gb:.2f} GB")
            print(f"已使用交换空间: {swap_used_gb:.2f} GB")
            print(f"空闲交换空间: {swap_free_gb:.2f} GB")
            print(f"交换空间使用率: {swap_mem.percent}%")
            print(f"换入页面数: {swap_mem.sin}")
            print(f"换出页面数: {swap_mem.sout}")
        else:
            print("交换空间: 未启用或不可用")
        
        print()
        
        # 内存使用分析
        print("3. 内存使用分析")
        print("-" * 40)
        
        percent = virtual_mem.percent
        if percent < 50:
            print("内存状态: 良好 - 系统内存充足")
        elif percent < 75:
            print("内存状态: 正常 - 内存使用适中")
        elif percent < 90:
            print("内存状态: 警告 - 内存使用较高，建议监控")
        else:
            print("内存状态: 严重 - 内存使用过高，可能需要优化")
        
        # 内存使用建议
        if swap_mem.percent > 50:
            print("建议: 交换空间使用较高，考虑增加物理内存或优化应用程序")
        
        if percent > 80:
            print("建议: 内存使用率较高，建议关闭不必要的应用程序或考虑增加内存")
        
        print("=" * 80)
        
        # 保存报告
        report = f"""内存信息详细报告
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
系统平台: {platform.platform()}
操作系统: {platform.system()}
系统架构: {platform.machine()}

虚拟内存信息:
- 总内存: {total_gb:.2f} GB
- 可用内存: {available_gb:.2f} GB
- 已使用内存: {used_gb:.2f} GB
- 空闲内存: {free_gb:.2f} GB
- 内存使用率: {virtual_mem.percent}%

交换内存信息:
- 总交换空间: {swap_total_gb:.2f} GB
- 已使用交换空间: {swap_used_gb:.2f} GB
- 空闲交换空间: {swap_free_gb:.2f} GB
- 交换空间使用率: {swap_mem.percent}%

内存状态分析: {'良好' if percent < 50 else '正常' if percent < 75 else '警告' if percent < 90 else '严重'}
"""
        
        with open('/memory_report.txt', 'w') as f:
            f.write(report)
        print("\n报告已保存到: /memory_report.txt")
        
        return {
            'total_memory_gb': total_gb,
            'available_memory_gb': available_gb,
            'used_memory_gb': used_gb,
            'memory_usage_percent': virtual_mem.percent,
            'swap_total_gb': swap_total_gb,
            'swap_used_gb': swap_used_gb,
            'swap_usage_percent': swap_mem.percent,
            'status': '良好' if percent < 50 else '正常' if percent < 75 else '警告' if percent < 90 else '严重'
        }
        
    except Exception as e:
        print(f"获取内存信息时出错: {e}")
        return {'error': str(e)}

if __name__ == "__main__":
    get_detailed_memory_report()