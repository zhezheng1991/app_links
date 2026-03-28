#!/usr/bin/env python3

# 尝试最基本的系统检查
try:
    import platform
    import sys
    import os
    
    print("基本环境检查开始...")
    print("=" * 50)
    
    # 操作系统
    print(f"操作系统: {platform.system()}")
    print(f"版本: {platform.release()}")
    print(f"平台: {platform.platform()}")
    
    # Python
    print(f"Python版本: {sys.version}")
    print(f"可执行文件: {sys.executable}")
    
    # 环境
    print(f"当前目录: {os.getcwd()}")
    print(f"OS名称: {os.name}")
    
    # 测试命令执行
    try:
        import subprocess
        
        # 最简单的命令测试
        result = subprocess.run(['echo', 'hello'], 
                               capture_output=True, 
                               text=True,
                               timeout=5)
        print(f"Shell命令测试: 成功 (返回码: {result.returncode})")
        print(f"输出: {result.stdout.strip()}")
    except Exception as e:
        print(f"Shell命令测试: 失败 ({str(e)[:50]})")
    
    print("=" * 50)
    
except Exception as e:
    print(f"检查失败: {str(e)}")