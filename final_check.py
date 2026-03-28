#!/usr/bin/env python3
"""
最终版系统环境检查 - 最简版本
"""

import platform
import sys
import os
import subprocess
import json
from datetime import datetime

def main():
    results = {
        "timestamp": datetime.now().isoformat(),
        "system_info": {},
        "python_info": {},
        "shell_support": {},
        "hardware_info": {},
        "environment": {}
    }
    
    # 收集系统信息
    results["system_info"] = {
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor()
    }
    
    # 收集Python信息
    results["python_info"] = {
        "version": platform.python_version(),
        "implementation": platform.python_implementation(),
        "compiler": platform.python_compiler(),
        "build": platform.python_build(),
        "executable": sys.executable,
        "prefix": sys.prefix
    }
    
    # 检查shell支持
    shell_tests = {}
    try:
        # 测试简单echo命令
        result = subprocess.run(['echo', 'test'], 
                               capture_output=True, 
                               text=True, 
                               timeout=2)
        shell_tests["simple_command"] = {
            "success": True,
            "output": result.stdout.strip(),
            "returncode": result.returncode
        }
    except Exception as e:
        shell_tests["simple_command"] = {
            "success": False,
            "error": str(e)
        }
    
    # 测试列出目录
    try:
        if platform.system() == "Linux" or platform.system() == "Darwin":
            result = subprocess.run(['ls', '-la', '/tmp'], 
                                   capture_output=True, 
                                   text=True, 
                                   timeout=5)
            shell_tests["list_directory"] = {
                "success": True,
                "output_lines": len(result.stdout.strip().split('\n')),
                "returncode": result.returncode
            }
        elif platform.system() == "Windows":
            result = subprocess.run(['dir', '/tmp'], 
                                   capture_output=True, 
                                   text=True, 
                                   shell=True,
                                   timeout=5)
            shell_tests["list_directory"] = {
                "success": True,
                "output_lines": len(result.stdout.strip().split('\n')),
                "returncode": result.returncode
            }
    except Exception as e:
        shell_tests["list_directory"] = {
            "success": False,
            "error": str(e)
        }
    
    results["shell_support"] = shell_tests
    
    # 收集硬件信息
    try:
        import multiprocessing
        results["hardware_info"]["cpu_count"] = multiprocessing.cpu_count()
    except:
        results["hardware_info"]["cpu_count"] = "unknown"
    
    # 收集环境信息
    results["environment"] = {
        "cwd": os.getcwd(),
        "os_name": os.name,
        "path_length": len(sys.path),
        "important_env_vars": {}
    }
    
    # 重要环境变量
    for var in ['PATH', 'HOME', 'USER', 'LANG', 'SHELL', 'TERM', 'PWD']:
        if var in os.environ:
            results["environment"]["important_env_vars"][var] = os.environ[var]
    
    return results

def print_report(results):
    """打印格式化报告"""
    print("=" * 80)
    print("系统环境详细检查报告")
    print("=" * 80)
    print(f"生成时间: {results['timestamp']}")
    print()
    
    # 操作系统信息
    print("1. 操作系统信息")
    print("-" * 40)
    si = results["system_info"]
    print(f"  系统类型: {si['system']}")
    print(f"  版本号: {si['release']}")
    print(f"  详细版本: {si['version']}")
    print(f"  完整平台: {si['platform']}")
    print(f"  机器架构: {si['machine']}")
    print(f"  处理器: {si['processor']}")
    print()
    
    # Python信息
    print("2. Python版本和运行时信息")
    print("-" * 40)
    pi = results["python_info"]
    print(f"  Python版本: {pi['version']}")
    print(f"  实现方式: {pi['implementation']}")
    print(f"  编译器: {pi['compiler']}")
    print(f"  构建信息: {pi['build']}")
    print(f"  可执行文件: {pi['executable']}")
    print(f"  安装路径: {pi['prefix']}")
    print()
    
    # Shell支持
    print("3. Shell命令支持检查")
    print("-" * 40)
    ss = results["shell_support"]
    print(f"  简单命令测试 (echo):")
    sc = ss.get("simple_command", {})
    if sc.get("success"):
        print(f"    ✓ 成功 - 输出: '{sc.get('output')}', 返回码: {sc.get('returncode')}")
    else:
        print(f"    ✗ 失败 - 错误: {sc.get('error', 'unknown')}")
    
    print(f"  目录列表测试:")
    ld = ss.get("list_directory", {})
    if ld.get("success"):
        print(f"    ✓ 成功 - 输出行数: {ld.get('output_lines')}, 返回码: {ld.get('returncode')}")
    else:
        print(f"    ✗ 失败 - 错误: {ld.get('error', 'unknown')}")
    print()
    
    # 硬件信息
    print("4. 硬件信息")
    print("-" * 40)
    hi = results["hardware_info"]
    print(f"  CPU核心数: {hi.get('cpu_count', 'unknown')}")
    print()
    
    # 环境信息
    print("5. 环境信息")
    print("-" * 40)
    env = results["environment"]
    print(f"  当前工作目录: {env['cwd']}")
    print(f"  OS名称: {env['os_name']}")
    print(f"  Python路径数量: {env['path_length']}")
    print(f"  重要环境变量:")
    for var, value in env["important_env_vars"].items():
        print(f"    {var}: {value}")
    print()
    
    # 总结
    print("6. 主要结论")
    print("-" * 40)
    os_type = results["system_info"]["system"]
    python_version = results["python_info"]["version"]
    shell_works = results["shell_support"]["simple_command"].get("success", False)
    
    print(f"  ✓ 操作系统: {os_type}")
    print(f"  ✓ Python版本: {python_version}")
    
    if shell_works:
        print(f"  ✅ Shell命令执行: 支持 (可执行shell命令)")
        print(f"     说明: 当前环境可以正常执行shell命令，包括subprocess调用")
    else:
        print(f"  ⚠️  Shell命令执行: 不支持或受限")
        print(f"     说明: 当前环境可能无法执行shell命令或权限受限")
    
    print()
    print("=" * 80)
    
    # 返回关键信息
    return {
        "os_type": os_type,
        "python_version": python_version,
        "shell_support": shell_works
    }

if __name__ == "__main__":
    try:
        results = main()
        key_info = print_report(results)
        
        # 保存详细报告到文件
        with open('/detailed_system_report.txt', 'w') as f:
            import pprint
            f.write(pprint.pformat(results, indent=2))
        
        print(f"\n详细报告已保存到: /detailed_system_report.txt")
        
    except Exception as e:
        print(f"检查过程中出错: {str(e)}")
        import traceback
        traceback.print_exc()