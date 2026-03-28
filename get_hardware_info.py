#!/usr/bin/env python3

import platform
import multiprocessing
import psutil
import subprocess
import sys
import os
from datetime import datetime

def bytes_to_gb(bytes_value):
    """将字节转换为GB"""
    return round(bytes_value / (1024 ** 3), 2)

def get_system_info():
    """获取系统信息"""
    info = {}
    
    try:
        # 操作系统信息
        info['platform'] = platform.platform()
        info['system'] = platform.system()
        info['release'] = platform.release()
        info['version'] = platform.version()
        info['machine'] = platform.machine()
        info['processor'] = platform.processor()
        info['architecture'] = platform.architecture()[0]
        
        # CPU信息
        info['cpu_count'] = multiprocessing.cpu_count()
        info['cpu_physical_cores'] = psutil.cpu_count(logical=False)
        info['cpu_logical_cores'] = psutil.cpu_count(logical=True)
        
        # 内存信息
        memory = psutil.virtual_memory()
        info['total_memory_gb'] = bytes_to_gb(memory.total)
        info['available_memory_gb'] = bytes_to_gb(memory.available)
        info['used_memory_gb'] = bytes_to_gb(memory.used)
        info['memory_percent'] = memory.percent
        
        # 磁盘信息
        disk = psutil.disk_usage('/')
        info['total_disk_gb'] = bytes_to_gb(disk.total)
        info['used_disk_gb'] = bytes_to_gb(disk.used)
        info['free_disk_gb'] = bytes_to_gb(disk.free)
        info['disk_percent'] = disk.percent
        
        # 系统启动时间
        info['boot_time'] = datetime.fromtimestamp(psutil.boot_time()).strftime('%Y-%m-%d %H:%M:%S')
        
        # 网络信息
        info['hostname'] = platform.node()
        
    except Exception as e:
        info['error'] = f"获取系统信息时出错: {str(e)}"
    
    return info

def run_command(cmd):
    """运行系统命令"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            return result.stdout.strip()
        else:
            return f"命令执行失败: {result.stderr.strip()}"
    except Exception as e:
        return f"命令执行异常: {str(e)}"

def generate_report():
    """生成硬件信息报告"""
    
    print("正在收集硬件信息...")
    
    # 获取Python系统信息
    system_info = get_system_info()
    
    # 尝试运行系统命令
    print("尝试执行系统命令...")
    cpu_brand = run_command("sysctl -n machdep.cpu.brand_string 2>/dev/null || echo '命令不可用'")
    cpu_cores = run_command("sysctl -n hw.ncpu 2>/dev/null || echo '命令不可用'")
    macos_version = run_command("sw_vers 2>/dev/null || echo '命令不可用'")
    uname_info = run_command("uname -a 2>/dev/null || echo '命令不可用'")
    memory_size = run_command("sysctl -n hw.memsize 2>/dev/null || echo '命令不可用'")
    
    # 格式化内存大小（如果可用）
    if memory_size.isdigit():
        memory_gb = bytes_to_gb(int(memory_size))
    else:
        memory_gb = memory_size
    
    # 生成报告
    report = f"""
============================================================
硬件信息报告
============================================================
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

1. CPU信息
------------------------------
CPU品牌和型号: {cpu_brand}
CPU核心数 (sysctl): {cpu_cores}
CPU逻辑核心数: {system_info.get('cpu_logical_cores', 'N/A')}
CPU物理核心数: {system_info.get('cpu_physical_cores', 'N/A')}
处理器: {system_info.get('processor', 'N/A')}

2. 内存信息
------------------------------
内存大小 (sysctl): {memory_gb} GB
总内存: {system_info.get('total_memory_gb', 'N/A')} GB
可用内存: {system_info.get('available_memory_gb', 'N/A')} GB
已用内存: {system_info.get('used_memory_gb', 'N/A')} GB
内存使用率: {system_info.get('memory_percent', 'N/A')}%

3. 操作系统信息
------------------------------
macOS版本: {macos_version}
系统架构 (uname): {uname_info}
平台: {system_info.get('platform', 'N/A')}
系统: {system_info.get('system', 'N/A')}
版本: {system_info.get('release', 'N/A')}
架构: {system_info.get('architecture', 'N/A')}
机器类型: {system_info.get('machine', 'N/A')}

4. 磁盘信息
------------------------------
总磁盘空间: {system_info.get('total_disk_gb', 'N/A')} GB
已用磁盘空间: {system_info.get('used_disk_gb', 'N/A')} GB
可用磁盘空间: {system_info.get('free_disk_gb', 'N/A')} GB
磁盘使用率: {system_info.get('disk_percent', 'N/A')}%

5. 其他信息
------------------------------
主机名: {system_info.get('hostname', 'N/A')}
系统启动时间: {system_info.get('boot_time', 'N/A')}

============================================================
报告完成
============================================================
"""
    
    print(report)
    
    # 保存报告
    with open('/hardware_info_report.txt', 'w') as f:
        f.write(report)
    
    print("报告已保存到: /hardware_info_report.txt")
    return report

if __name__ == "__main__":
    generate_report()