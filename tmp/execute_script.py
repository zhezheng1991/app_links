import subprocess
import json

# 直接执行原始脚本并处理输出
try:
    result = subprocess.run(
        ["python3", "/skills/local/get-mac-system-info/scripts/main.py"], 
        capture_output=True, 
        text=True
    )
    
    if result.returncode == 0:
        # 解析JSON输出
        system_info = json.loads(result.stdout)
        
        # 提取内存相关信息
        memory_gib = system_info.get('memory_gib')
        platform_info = system_info.get('platform', '')
        hostname = system_info.get('hostname', '')
        
        # 生成详细的内存信息报告
        print("=== Mac系统内存信息详细报告 ===")
        print(f"主机名: {hostname}")
        print(f"系统平台: {platform_info}")
        
        if memory_gib is not None:
            print(f"物理内存大小: {memory_gib} GB")
            
            print("\n=== 内存容量换算 ===")
            print(f"- 以GB为单位: {memory_gib} GB")
            print(f"- 以MB为单位: {memory_gib * 1024:.0f} MB")
            print(f"- 以字节为单位: {memory_gib * (1024**3):.0f} bytes")
            
            print("\n=== 内存容量评估 ===")
            if memory_gib >= 32:
                print("级别: 优秀 (32GB及以上)")
                print("适合: 专业视频编辑、3D渲染、虚拟机集群")
            elif memory_gib >= 16:
                print("级别: 良好 (16GB-32GB)")
                print("适合: 软件开发、中等负载虚拟机、多媒体处理")
            elif memory_gib >= 8:
                print("级别: 标准 (8GB-16GB)")
                print("适合: 日常办公、网页浏览、轻度编程")
            else:
                print("级别: 基础 (8GB以下)")
                print("适合: 基本文档处理、网页浏览")
        else:
            print("内存信息: 无法获取")
        
        print("\n=== 其他系统信息 ===")
        print(f"CPU型号: {system_info.get('cpu', 'N/A')}")
        print(f"系统版本: {system_info.get('sw_vers', 'N/A')}")
        print(f"内核信息: {system_info.get('uname', 'N/A')}")
        
    else:
        print(f"脚本执行失败:")
        print(f"错误输出: {result.stderr}")
        
except Exception as e:
    print(f"执行过程中发生错误: {e}")