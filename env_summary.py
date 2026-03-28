#!/usr/bin/env python3
"""
环境信息摘要 - 直接检查
"""

def check_environment():
    """直接检查环境信息"""
    import platform
    import sys
    import os
    
    summary = []
    
    # 基本信息
    summary.append("=" * 60)
    summary.append("系统环境信息摘要")
    summary.append("=" * 60)
    
    # 操作系统
    os_name = platform.system()
    os_release = platform.release()
    os_version = platform.version()
    summary.append(f"操作系统: {os_name} {os_release}")
    summary.append(f"版本详情: {os_version}")
    summary.append(f"平台架构: {platform.machine()}")
    summary.append(f"处理器: {platform.processor()}")
    
    # Python信息
    python_version = platform.python_version()
    python_impl = platform.python_implementation()
    summary.append(f"Python版本: {python_version} ({python_impl})")
    summary.append(f"可执行文件: {sys.executable}")
    summary.append(f"安装路径: {sys.prefix}")
    
    # Shell支持检查
    summary.append(f"OS名称: {os.name}")
    
    # 尝试导入subprocess
    try:
        import subprocess
        summary.append("subprocess模块: ✓ 可用")
        
        # 测试简单命令
        try:
            import shutil
            summary.append(f"shutil模块: ✓ 可用")
        except:
            summary.append(f"shutil模块: ✗ 不可用")
            
        # 测试基本命令执行
        try:
            result = subprocess.run(['true'], capture_output=True, timeout=2)
            summary.append("基本命令执行: ✓ 可用 (true命令成功)")
        except:
            summary.append("基本命令执行: ✗ 不可用或受限")
            
    except ImportError:
        summary.append("subprocess模块: ✗ 不可用")
    
    # 文件系统访问
    try:
        cwd = os.getcwd()
        files_in_root = len(os.listdir('/'))
        summary.append(f"当前目录: {cwd}")
        summary.append(f"根目录文件数: {files_in_root}")
        summary.append("文件系统访问: ✓ 正常")
    except Exception as e:
        summary.append(f"文件系统访问: ✗ 受限 ({str(e)})")
    
    # 环境变量
    env_vars_to_check = ['PATH', 'HOME', 'USER', 'LANG', 'SHELL']
    env_summary = []
    for var in env_vars_to_check:
        if var in os.environ:
            value = os.environ[var]
            # 截断过长的值
            if len(value) > 50:
                value = value[:50] + "..."
            env_summary.append(f"{var}: {value}")
    
    summary.append(f"环境变量: {len(env_summary)}个重要变量已设置")
    
    # 总结
    summary.append("\n" + "=" * 60)
    summary.append("主要结论:")
    summary.append(f"1. 运行在 {os_name} 系统上")
    summary.append(f"2. 使用 Python {python_version}")
    summary.append(f"3. 文件系统访问: {'正常' if '文件系统访问: ✓ 正常' in summary else '受限'}")
    
    if "subprocess模块: ✓ 可用" in summary and "基本命令执行: ✓ 可用" in summary:
        summary.append(f"4. Shell命令执行: 支持")
        summary.append(f"5. 可以执行外部程序")
    else:
        summary.append(f"4. Shell命令执行: 不支持或受限")
        summary.append(f"5. 外部程序执行可能受限")
    
    summary.append("=" * 60)
    
    return "\n".join(summary)

if __name__ == "__main__":
    try:
        result = check_environment()
        print(result)
        
        # 保存结果到文件
        with open('/environment_summary.txt', 'w') as f:
            f.write(result)
            
        print("\n详细报告已保存到: /environment_summary.txt")
        
    except Exception as e:
        print(f"检查过程中出错: {str(e)}")
        import traceback
        traceback.print_exc()