#!/usr/bin/env python3
"""
立即检查 - 不依赖外部执行
"""

# 导入必要的模块
try:
    import platform
    import sys
    import os
    import datetime
    
    print("=" * 70)
    print("立即系统环境检查")
    print(f"检查时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    
    # 1. 操作系统信息
    print("\n1. 操作系统信息")
    print("-" * 40)
    print(f"系统: {platform.system()}")
    print(f"发行版: {platform.release()}")
    print(f"版本: {platform.version()}")
    print(f"平台: {platform.platform()}")
    print(f"机器: {platform.machine()}")
    print(f"处理器: {platform.processor()}")
    
    # 2. Python信息  
    print("\n2. Python信息")
    print("-" * 40)
    print(f"版本: {platform.python_version()}")
    print(f"实现: {platform.python_implementation()}")
    print(f"编译器: {platform.python_compiler()}")
    print(f"构建日期: {platform.python_build()[1]}")
    print(f"可执行文件: {sys.executable}")
    print(f"安装路径: {sys.prefix}")
    print(f"Python路径数: {len(sys.path)}")
    
    # 3. Shell命令支持
    print("\n3. Shell命令支持检查")
    print("-" * 40)
    print(f"OS名称: {os.name}")
    
    # 测试subprocess可用性
    try:
        import subprocess
        print(f"subprocess模块: 可用")
        
        # 测试是否能执行命令
        try:
            # 使用最安全的测试命令
            if platform.system() in ['Linux', 'Darwin']:
                result = subprocess.run(['/bin/echo', 'test'], 
                                       capture_output=True, 
                                       text=True, 
                                       timeout=2)
            else:  # Windows
                result = subprocess.run(['cmd', '/c', 'echo', 'test'], 
                                       capture_output=True, 
                                       text=True, 
                                       timeout=2)
            
            print(f"命令执行测试: 成功")
            print(f"  返回码: {result.returncode}")
            print(f"  输出: {result.stdout.strip()}")
            shell_support = "支持"
        except Exception as cmd_error:
            print(f"命令执行测试: 失败 - {str(cmd_error)[:100]}")
            shell_support = "受限"
            
    except ImportError:
        print(f"subprocess模块: 不可用")
        shell_support = "不支持"
    
    # 4. 文件系统和环境
    print("\n4. 文件系统和环境")
    print("-" * 40)
    print(f"当前目录: {os.getcwd()}")
    
    # 检查目录权限
    try:
        test_file = "/tmp/test_env_check.txt"
        with open(test_file, "w") as f:
            f.write("test")
        os.remove(test_file)
        print(f"文件写入测试: 成功")
    except Exception as e:
        print(f"文件写入测试: 失败 - {str(e)[:50]}")
    
    # 环境变量
    env_count = len(os.environ)
    print(f"环境变量数: {env_count}")
    
    # 重要环境变量
    important = ['PATH', 'HOME', 'USER', 'LANG', 'PWD']
    for var in important:
        if var in os.environ:
            val = os.environ[var]
            if var == 'PATH' and len(val) > 80:
                val = val[:80] + "..."
            print(f"  {var}: {val}")
    
    # 5. 基本系统信息
    print("\n5. 基本系统信息")
    print("-" * 40)
    try:
        import multiprocessing
        cpu_count = multiprocessing.cpu_count()
        print(f"CPU核心数: {cpu_count}")
    except:
        print(f"CPU核心数: 无法获取")
    
    print("\n" + "=" * 70)
    print("检查总结")
    print("-" * 70)
    print(f"✅ 操作系统: {platform.system()} {platform.release()}")
    print(f"✅ Python版本: {platform.python_version()}")
    print(f"✅ 文件访问: {'正常' if '文件写入测试: 成功' in locals() else '受限'}")
    print(f"✅ Shell支持: {shell_support}")
    
    if shell_support == "支持":
        print(f"   说明: 可以执行外部shell命令")
    elif shell_support == "受限":
        print(f"   说明: 执行外部命令可能受限制")
    else:
        print(f"   说明: 无法执行外部shell命令")
    
    print("\n" + "=" * 70)
    
except Exception as e:
    print(f"检查过程中出错: {str(e)}")
    import traceback
    traceback.print_exc()