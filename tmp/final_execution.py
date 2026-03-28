import subprocess
import json

print("正在获取Mac系统内存信息...")
print("=" * 60)

# 方法1：直接执行Python脚本
try:
    result = subprocess.run(
        ["python3", "/skills/local/get-mac-system-info/scripts/main.py"], 
        capture_output=True, 
        text=True,
        timeout=30
    )
    
    if result.returncode == 0:
        print("✅ 脚本执行成功！")
        print("\n原始JSON输出:")
        print(result.stdout)
        
        # 解析JSON
        data = json.loads(result.stdout)
        
        print("\n" + "=" * 60)
        print("=== MAC系统内存信息详细报告 ===")
        print("=" * 60)
        
        # 内存信息
        memory_gb = data.get('memory_gib')
        if memory_gb is not None:
            print(f"\n💾 内存容量: {memory_gb} GB")
            
            print("\n📊 内存容量换算:")
            print(f"  • GB: {memory_gb} GB")
            print(f"  • MB: {memory_gb * 1024:.0f} MB")
            print(f"  • 字节: {memory_gb * (1024**3):.0f} bytes")
            
            print("\n📈 内存容量评估:")
            if memory_gb >= 32:
                print("  ⭐ 级别: 优秀 (32GB及以上)")
                print("  🎯 适合: 专业视频编辑、3D渲染、虚拟机集群")
            elif memory_gb >= 16:
                print("  ✅ 级别: 良好 (16GB-32GB)")
                print("  🎯 适合: 软件开发、中等负载虚拟机、多媒体处理")
            elif memory_gb >= 8:
                print("  🔶 级别: 标准 (8GB-16GB)")
                print("  🎯 适合: 日常办公、网页浏览、轻度编程")
            else:
                print("  🔸 级别: 基础 (8GB以下)")
                print("  🎯 适合: 基本文档处理、网页浏览")
        else:
            print("\n❌ 无法获取内存信息")
        
        # 其他系统信息
        print(f"\n🖥️  其他系统信息:")
        print(f"  • 主机名: {data.get('hostname', 'N/A')}")
        print(f"  • 系统平台: {data.get('platform', 'N/A')}")
        print(f"  • CPU型号: {data.get('cpu', 'N/A')}")
        print(f"  • 系统版本: {data.get('sw_vers', 'N/A')}")
        print(f"  • 内核信息: {data.get('uname', 'N/A')}")
        
    else:
        print("❌ 脚本执行失败:")
        print(f"错误: {result.stderr}")
        
except subprocess.TimeoutExpired:
    print("❌ 脚本执行超时")
except Exception as e:
    print(f"❌ 执行错误: {e}")

print("\n" + "=" * 60)
print("报告生成完成")