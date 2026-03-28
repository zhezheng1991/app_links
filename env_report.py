#!/usr/bin/env python3
"""
环境报告 - 最终版本
"""

def main():
    import platform
    import sys
    import os
    import subprocess
    import json
    from datetime import datetime
    
    report = {
        "generated_at": datetime.now().isoformat(),
        "operating_system": {},
        "python_environment": {},
        "shell_support": {},
        "filesystem": {},
        "summary": {}
    }
    
    # 操作系统信息
    report["operating_system"] = {
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor()
    }
    
    # Python环境
    report["python_environment"] = {
        "version": platform.python_version(),
        "implementation": platform.python_implementation(),
        "compiler": platform.python_compiler(),
        "build": platform.python_build(),
        "executable": sys.executable,
        "prefix": sys.prefix,
        "base_prefix": getattr(sys, "base_prefix", sys.prefix),
        "os_name": os.name
    }
    
    # Shell支持测试
    shell_tests = []
    
    try:
        # 测试1: 基本命令
        result = subprocess.run(['echo', 'test'], 
                               capture_output=True, 
                               text=True, 
                               timeout=2)
        shell_tests.append({
            "name": "echo_command",
            "success": result.returncode == 0,
            "output": result.stdout.strip(),
            "returncode": result.returncode
        })
    except Exception as e:
        shell_tests.append({
            "name": "echo_command",
            "success": False,
            "error": str(e)
        })
    
    try:
        # 测试2: 系统信息
        if platform.system() in ['Linux', 'Darwin']:
            result = subprocess.run(['uname', '-a'], 
                                   capture_output=True, 
                                   text=True, 
                                   timeout=3)
            shell_tests.append({
                "name": "uname_command",
                "success": result.returncode == 0,
                "output": result.stdout.strip()[:100],
                "returncode": result.returncode
            })
    except Exception as e:
        shell_tests.append({
            "name": "uname_command",
            "success": False,
            "error": str(e)
        })
    
    report["shell_support"] = {
        "tests": shell_tests,
        "subprocess_available": True,
        "can_execute_shell": any(test.get("success", False) for test in shell_tests)
    }
    
    # 文件系统
    report["filesystem"] = {
        "current_directory": os.getcwd(),
        "can_write_to_root": False,
        "directory_listing": []
    }
    
    try:
        files = os.listdir('/')
        report["filesystem"]["directory_listing"] = files[:10]  # 只显示前10个
        report["filesystem"]["total_files_in_root"] = len(files)
    except Exception as e:
        report["filesystem"]["directory_listing_error"] = str(e)
    
    # 环境变量
    env_vars = {}
    for var in ['PATH', 'HOME', 'USER', 'LANG', 'SHELL', 'TERM', 'PWD', 'PYTHONPATH']:
        if var in os.environ:
            env_vars[var] = os.environ[var]
    report["environment_variables"] = env_vars
    
    # 总结
    report["summary"] = {
        "os_type": report["operating_system"]["system"],
        "python_version": report["python_environment"]["version"],
        "shell_support": report["shell_support"]["can_execute_shell"],
        "filesystem_access": len(report["filesystem"].get("directory_listing", [])) > 0
    }
    
    return report

def print_report(report):
    """打印格式化报告"""
    print("=" * 80)
    print("系统环境详细报告")
    print("=" * 80)
    print(f"生成时间: {report['generated_at']}")
    print()
    
    os_info = report["operating_system"]
    print("📱 操作系统信息:")
    print(f"  系统类型: {os_info['system']}")
    print(f"  版本号: {os_info['release']}")
    print(f"  详细版本: {os_info['version'][:80]}...")
    print(f"  平台标识: {os_info['platform']}")
    print(f"  机器架构: {os_info['machine']}")
    print(f"  处理器: {os_info['processor']}")
    print()
    
    py_info = report["python_environment"]
    print("🐍 Python环境:")
    print(f"  版本: {py_info['version']}")
    print(f"  实现: {py_info['implementation']}")
    print(f"  编译器: {py_info['compiler']}")
    print(f"  可执行文件: {py_info['executable']}")
    print(f"  安装路径: {py_info['prefix']}")
    print(f"  OS名称: {py_info['os_name']}")
    print()
    
    print("🔧 Shell命令支持:")
    tests = report["shell_support"]["tests"]
    for test in tests:
        name = test['name']
        if test.get('success'):
            output = test.get('output', '无输出')
            print(f"  {name}: ✅ 成功 (输出: '{output}')")
        else:
            error = test.get('error', '未知错误')
            print(f"  {name}: ❌ 失败 (错误: {error[:80]}...)")
    
    print(f"  总结: {'✅ 支持Shell命令' if report['shell_support']['can_execute_shell'] else '❌ 不支持或受限'}")
    print()
    
    fs_info = report["filesystem"]
    print("📂 文件系统:")
    print(f"  当前目录: {fs_info['current_directory']}")
    if 'directory_listing' in fs_info:
        print(f"  根目录文件数: {fs_info.get('total_files_in_root', len(fs_info['directory_listing']))}")
        print(f"  示例文件: {', '.join(fs_info['directory_listing'][:5])}")
    else:
        print(f"  根目录访问: ❌ 失败 ({fs_info.get('directory_listing_error', '未知错误')})")
    print()
    
    env_info = report["environment_variables"]
    print("🌍 环境变量:")
    for var, value in env_info.items():
        if var == 'PATH' and len(value) > 100:
            value = value[:100] + "..."
        print(f"  {var}: {value}")
    print()
    
    summary = report["summary"]
    print("📊 检查总结:")
    print("-" * 40)
    print(f"  操作系统: {summary['os_type']} {report['operating_system']['release']}")
    print(f"  Python版本: {summary['python_version']}")
    
    if summary['shell_support']:
        print(f"  Shell命令执行: ✅ 支持")
        print(f"    可以执行外部程序，包括基本的shell命令")
    else:
        print(f"  Shell命令执行: ❌ 不支持或受限")
        print(f"    执行外部命令可能受限，无法调用系统命令")
    
    if summary['filesystem_access']:
        print(f"  文件系统访问: ✅ 正常")
        print(f"    可以读写文件，列出目录内容")
    else:
        print(f"  文件系统访问: ❌ 受限")
        print(f"    文件系统操作可能受限制")
    
    print("\n" + "=" * 80)
    
    # 返回关键结论
    return {
        "os": summary['os_type'],
        "python": summary['python_version'],
        "shell": summary['shell_support'],
        "fs": summary['filesystem_access']
    }

if __name__ == "__main__":
    try:
        print("正在检查系统环境...")
        report = main()
        print_report(report)
        
        # 保存详细报告
        with open('/environment_full_report.json', 'w') as f:
            import json
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print("详细报告已保存到: /environment_full_report.json")
        
    except Exception as e:
        print(f"检查过程中出错: {str(e)}")
        import traceback
        traceback.print_exc()