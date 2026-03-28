#!/usr/bin/env python3
"""
系统环境检查脚本
用于获取操作系统信息、Python版本和运行时信息
"""

import platform
import sys
import os
import subprocess
import json
import psutil
import multiprocessing
from datetime import datetime
import traceback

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
        
        # Python信息
        info['python_version'] = platform.python_version()
        info['python_implementation'] = platform.python_implementation()
        info['python_build'] = platform.python_build()
        info['python_compiler'] = platform.python_compiler()
        
        # 运行环境信息
        info['executable'] = sys.executable
        info['prefix'] = sys.prefix
        info['base_prefix'] = getattr(sys, 'base_prefix', sys.prefix)
        info['exec_prefix'] = sys.exec_prefix
        info['path'] = sys.path[:10]  # 只显示前10个路径
        
        # 当前工作目录
        info['cwd'] = os.getcwd()
        
        # 环境变量
        info['env_vars'] = {k: v for k, v in os.environ.items() if not k.startswith('_')}
        
        # 检查是否支持shell命令
        info['shell_support'] = check_shell_support()
        
        # 尝试获取硬件信息
        try:
            info['hardware'] = get_hardware_info()
        except Exception as e:
            info['hardware_error'] = str(e)
            
    except Exception as e:
        info['error'] = str(e)
        info['traceback'] = traceback.format_exc()
        
    return info

def check_shell_support():
    """检查shell命令支持"""
    support_info = {
        'has_subprocess': True,
        'has_os_system': True,
        'has_shutil': True
    }
    
    try:
        # 测试subprocess
        result = subprocess.run(['echo', 'test'], 
                              capture_output=True, 
                              text=True, 
                              timeout=2)
        support_info['subprocess_test'] = 'success'
        support_info['subprocess_output'] = result.stdout.strip()
    except Exception as e:
        support_info['subprocess_test'] = f'failed: {str(e)}'
    
    try:
        # 测试os.system
        if os.name == 'posix':
            test_cmd = 'echo test'
        else:
            test_cmd = 'echo test'
            
        return_code = os.system(test_cmd)
        support_info['os_system_test'] = f'return code: {return_code}'
    except Exception as e:
        support_info['os_system_test'] = f'failed: {str(e)}'
    
    return support_info

def get_hardware_info():
    """获取硬件信息"""
    hardware = {}
    
    try:
        # CPU信息
        hardware['cpu_count'] = multiprocessing.cpu_count()
        hardware['cpu_count_logical'] = psutil.cpu_count(logical=True)
        hardware['cpu_count_physical'] = psutil.cpu_count(logical=False)
        
        # 内存信息
        mem = psutil.virtual_memory()
        hardware['memory_total'] = mem.total
        hardware['memory_available'] = mem.available
        hardware['memory_percent'] = mem.percent
        hardware['memory_used'] = mem.used
        
        # 磁盘信息
        disk = psutil.disk_usage('/')
        hardware['disk_total'] = disk.total
        hardware['disk_used'] = disk.used
        hardware['disk_free'] = disk.free
        hardware['disk_percent'] = disk.percent
        
        # 网络信息（如果有）
        try:
            net_info = psutil.net_if_addrs()
            hardware['network_interfaces'] = list(net_info.keys())
        except:
            hardware['network_interfaces'] = 'unavailable'
            
    except ImportError as e:
        hardware['error'] = f'psutil not available: {str(e)}'
    except Exception as e:
        hardware['error'] = str(e)
        
    return hardware

def format_info(info):
    """格式化输出信息"""
    output = []
    output.append("=" * 80)
    output.append("系统环境检查报告")
    output.append("=" * 80)
    output.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    output.append("")
    
    # 操作系统信息
    output.append("1. 操作系统信息")
    output.append("-" * 40)
    output.append(f"平台: {info.get('platform', 'N/A')}")
    output.append(f"系统: {info.get('system', 'N/A')}")
    output.append(f"版本: {info.get('release', 'N/A')} ({info.get('version', 'N/A')})")
    output.append(f"架构: {info.get('machine', 'N/A')}")
    output.append(f"处理器: {info.get('processor', 'N/A')}")
    output.append("")
    
    # Python信息
    output.append("2. Python版本和运行时信息")
    output.append("-" * 40)
    output.append(f"Python版本: {info.get('python_version', 'N/A')}")
    output.append(f"实现: {info.get('python_implementation', 'N/A')}")
    output.append(f"编译器: {info.get('python_compiler', 'N/A')}")
    output.append(f"构建信息: {info.get('python_build', 'N/A')}")
    output.append(f"可执行文件: {info.get('executable', 'N/A')}")
    output.append(f"安装路径: {info.get('prefix', 'N/A')}")
    output.append("")
    
    # Shell支持信息
    output.append("3. Shell命令支持检查")
    output.append("-" * 40)
    shell_info = info.get('shell_support', {})
    for key, value in shell_info.items():
        output.append(f"{key}: {value}")
    output.append("")
    
    # 硬件信息
    output.append("4. 硬件信息")
    output.append("-" * 40)
    hardware = info.get('hardware', {})
    if hardware:
        if 'error' in hardware:
            output.append(f"错误: {hardware['error']}")
        else:
            output.append(f"CPU核心数 (逻辑): {hardware.get('cpu_count_logical', 'N/A')}")
            output.append(f"CPU核心数 (物理): {hardware.get('cpu_count_physical', 'N/A')}")
            
            # 内存信息（转换为GB）
            mem_total_gb = hardware.get('memory_total', 0) / (1024**3)
            mem_used_gb = hardware.get('memory_used', 0) / (1024**3)
            output.append(f"总内存: {mem_total_gb:.2f} GB")
            output.append(f"已使用内存: {mem_used_gb:.2f} GB")
            output.append(f"内存使用率: {hardware.get('memory_percent', 'N/A')}%")
            
            # 磁盘信息（转换为GB）
            disk_total_gb = hardware.get('disk_total', 0) / (1024**3)
            disk_used_gb = hardware.get('disk_used', 0) / (1024**3)
            disk_free_gb = hardware.get('disk_free', 0) / (1024**3)
            output.append(f"总磁盘空间: {disk_total_gb:.2f} GB")
            output.append(f"已使用空间: {disk_used_gb:.2f} GB")
            output.append(f"可用空间: {disk_free_gb:.2f} GB")
            output.append(f"磁盘使用率: {hardware.get('disk_percent', 'N/A')}%")
            
            if 'network_interfaces' in hardware:
                if isinstance(hardware['network_interfaces'], list):
                    output.append(f"网络接口: {', '.join(hardware['network_interfaces'][:5])}")
                else:
                    output.append(f"网络接口: {hardware['network_interfaces']}")
    else:
        output.append("硬件信息不可用")
    output.append("")
    
    # 当前工作目录和环境
    output.append("5. 当前工作目录和环境")
    output.append("-" * 40)
    output.append(f"当前工作目录: {info.get('cwd', 'N/A')}")
    output.append("")
    output.append("Python路径 (前10个):")
    for i, path in enumerate(info.get('path', [])[:10]):
        output.append(f"  {i+1}. {path}")
    output.append("")
    
    # 重要的环境变量
    output.append("重要的环境变量:")
    env_vars = info.get('env_vars', {})
    important_vars = ['PATH', 'HOME', 'USER', 'LANG', 'LC_ALL', 'PYTHONPATH']
    for var in important_vars:
        if var in env_vars:
            output.append(f"  {var}: {env_vars[var]}")
    
    output.append("")
    output.append("=" * 80)
    output.append("检查完成")
    output.append("=" * 80)
    
    return "\n".join(output)

def main():
    """主函数"""
    print("正在检查系统环境...")
    print("")
    
    info = get_system_info()
    
    # 输出格式化报告
    report = format_info(info)
    print(report)
    
    # 同时保存到文件
    with open('/system_env_report.txt', 'w') as f:
        f.write(report)
    
    # 也保存JSON格式的完整信息
    with open('/system_env_full.json', 'w') as f:
        json.dump(info, f, indent=2, default=str)
    
    print("\n报告已保存到:")
    print("  /system_env_report.txt (可读格式)")
    print("  /system_env_full.json (完整JSON格式)")
    
    # 返回操作系统类型和shell支持状态
    return {
        'os_type': info.get('system', 'unknown'),
        'shell_support': info.get('shell_support', {}),
        'python_version': info.get('python_version', 'unknown')
    }

if __name__ == "__main__":
    try:
        result = main()
        print(f"\n主要结论:")
        print(f"- 操作系统: {result['os_type']}")
        print(f"- Python版本: {result['python_version']}")
        print(f"- Shell支持: {'可用' if result['shell_support'].get('subprocess_test') == 'success' else '受限'}")
    except Exception as e:
        print(f"检查过程中出错: {str(e)}")
        traceback.print_exc()