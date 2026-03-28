#!/usr/bin/env python3
"""
简化版系统环境检查脚本
用于获取操作系统信息、Python版本和运行时信息
"""

import platform
import sys
import os
import subprocess
import json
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
        
        # 基本的硬件信息（不使用psutil）
        info['hardware'] = get_basic_hardware_info()
            
    except Exception as e:
        info['error'] = str(e)
        info['traceback'] = traceback.format_exc()
        
    return info

def check_shell_support():
    """检查shell命令支持"""
    support_info = {
        'has_subprocess': True,
        'has_os_system': True,
        'has_shutil': True,
        'os_name': os.name
    }
    
    try:
        # 测试subprocess
        result = subprocess.run(['echo', 'shell_test'], 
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
            test_cmd = 'echo os_system_test'
        else:
            test_cmd = 'echo os_system_test'
            
        return_code = os.system(test_cmd)
        support_info['os_system_test'] = f'return code: {return_code}'
    except Exception as e:
        support_info['os_system_test'] = f'failed: {str(e)}'
    
    # 测试更复杂的shell命令
    try:
        if os.name == 'posix':
            result = subprocess.run(['ls', '-la', '/'], 
                                   capture_output=True, 
                                   text=True, 
                                   timeout=5)
            support_info['complex_command_test'] = 'success'
            support_info['ls_output_lines'] = len(result.stdout.strip().split('\n'))
        else:
            result = subprocess.run(['dir', '/'], 
                                   capture_output=True, 
                                   text=True, 
                                   shell=True,
                                   timeout=5)
            support_info['complex_command_test'] = 'success'
            support_info['dir_output_lines'] = len(result.stdout.strip().split('\n'))
    except Exception as e:
        support_info['complex_command_test'] = f'failed: {str(e)}'
    
    return support_info

def get_basic_hardware_info():
    """获取基本的硬件信息（不使用psutil）"""
    hardware = {}
    
    try:
        # CPU信息
        hardware['cpu_count'] = multiprocessing.cpu_count()
        
        # 尝试通过其他方式获取更多信息
        if os.name == 'posix':
            try:
                # Linux/MacOS获取CPU信息
                result = subprocess.run(['lscpu'], capture_output=True, text=True, timeout=2)
                if result.returncode == 0:
                    hardware['cpu_info'] = 'available via lscpu'
            except:
                pass
        elif os.name == 'nt':
            try:
                # Windows获取CPU信息
                result = subprocess.run(['wmic', 'cpu', 'get', 'name'], 
                                       capture_output=True, 
                                       text=True, 
                                       timeout=2)
                if result.returncode == 0:
                    hardware['cpu_info'] = 'available via wmic'
            except:
                pass
        
        # 内存信息（简单方法）
        try:
            if os.name == 'posix':
                result = subprocess.run(['free', '-h'], capture_output=True, text=True, timeout=2)
                if result.returncode == 0:
                    hardware['memory_info'] = 'available via free'
            elif os.name == 'nt':
                result = subprocess.run(['wmic', 'memorychip', 'get', 'capacity'], 
                                       capture_output=True, 
                                       text=True, 
                                       timeout=2)
                if result.returncode == 0:
                    hardware['memory_info'] = 'available via wmic'
        except:
            pass
            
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
    output.append(f"OS名称: {shell_info.get('os_name', 'N/A')}")
    output.append(f"subprocess测试: {shell_info.get('subprocess_test', 'N/A')}")
    output.append(f"subprocess输出: {shell_info.get('subprocess_output', 'N/A')}")
    output.append(f"os.system测试: {shell_info.get('os_system_test', 'N/A')}")
    output.append(f"复杂命令测试: {shell_info.get('complex_command_test', 'N/A')}")
    
    # 显示一些示例输出
    if 'ls_output_lines' in shell_info:
        output.append(f"ls命令输出行数: {shell_info.get('ls_output_lines', 'N/A')}")
    elif 'dir_output_lines' in shell_info:
        output.append(f"dir命令输出行数: {shell_info.get('dir_output_lines', 'N/A')}")
    
    output.append("")
    
    # 硬件信息
    output.append("4. 硬件信息")
    output.append("-" * 40)
    hardware = info.get('hardware', {})
    if hardware:
        if 'error' in hardware:
            output.append(f"错误: {hardware['error']}")
        else:
            output.append(f"CPU核心数: {hardware.get('cpu_count', 'N/A')}")
            if 'cpu_info' in hardware:
                output.append(f"CPU详细信息: {hardware['cpu_info']}")
            if 'memory_info' in hardware:
                output.append(f"内存信息: {hardware['memory_info']}")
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
    important_vars = ['PATH', 'HOME', 'USER', 'LANG', 'LC_ALL', 'PYTHONPATH', 'SHELL', 'TERM']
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
    try:
        with open('/system_env_report.txt', 'w') as f:
            f.write(report)
        print("\n报告已保存到: /system_env_report.txt")
    except Exception as e:
        print(f"\n保存报告时出错: {str(e)}")
    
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
        shell_test = result['shell_support'].get('subprocess_test', 'unknown')
        print(f"- Shell支持: {'可用' if 'success' in str(shell_test) else '受限或不可用'}")
    except Exception as e:
        print(f"检查过程中出错: {str(e)}")
        traceback.print_exc()