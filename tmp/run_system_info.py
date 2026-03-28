import subprocess
import json

# 执行系统信息收集脚本
result = subprocess.run(["/skills/local/get-mac-system-info/scripts/main.py"], 
                       capture_output=True, text=True)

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
    print(f"内存大小: {memory_gib} GB")
    
    if memory_gib:
        print("\n=== 内存换算 ===")
        print(f"- 以GB为单位: {memory_gib} GB")
        print(f"- 以MB为单位: {memory_gib * 1024:.0f} MB")
        print(f"- 以字节为单位: {memory_gib * (1024**3):.0f} bytes")
        
        print("\n=== 内存性能评估 ===")
        if memory_gib >= 32:
            print("内存容量: 优秀 (32GB及以上)")
        elif memory_gib >= 16:
            print("内存容量: 良好 (16GB-32GB)")
        elif memory_gib >= 8:
            print("内存容量: 标准 (8GB-16GB)")
        else:
            print("内存容量: 基础 (8GB以下)")
    
    print("\n=== 其他系统信息 ===")
    print(f"CPU信息: {system_info.get('cpu', 'N/A')}")
    print(f"系统版本: {system_info.get('sw_vers', 'N/A')}")
    print(f"内核信息: {system_info.get('uname', 'N/A')}")
    
else:
    print(f"执行失败: {result.stderr}")