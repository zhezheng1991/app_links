import subprocess
import platform
import socket

def get_mac_memory_info():
    """获取Mac系统内存信息"""
    print("正在获取Mac系统内存信息...")
    print("=" * 60)
    
    # 系统基本信息
    print("\n🖥️ 系统基本信息:")
    print(f"  • 主机名: {socket.gethostname()}")
    print(f"  • 系统平台: {platform.platform()}")
    print(f"  • 处理器架构: {platform.machine()}")
    
    # 获取内存信息
    print("\n💾 内存信息:")
    
    try:
        # 使用sysctl获取物理内存
        result = subprocess.run(
            ["sysctl", "-n", "hw.memsize"], 
            capture_output=True, 
            text=True
        )
        
        if result.returncode == 0:
            mem_bytes = int(result.stdout.strip())
            mem_gb = round(mem_bytes / (1024 ** 3), 2)
            mem_mb = round(mem_bytes / (1024 ** 2), 2)
            
            print(f"  ✅ 物理内存大小: {mem_gb} GB ({mem_mb} MB)")
            print(f"  • 字节表示: {mem_bytes:,} bytes")
            
            # 内存容量评估
            print(f"\n📊 内存容量评估:")
            if mem_gb >= 32:
                print(f"  ⭐ 级别: 优秀 (32GB及以上)")
                print(f"  🎯 适合: 专业视频编辑、3D渲染、虚拟机集群")
            elif mem_gb >= 16:
                print(f"  ✅ 级别: 良好 (16GB-32GB)")
                print(f"  🎯 适合: 软件开发、中等负载虚拟机、多媒体处理")
            elif mem_gb >= 8:
                print(f"  🔶 级别: 标准 (8GB-16GB)")
                print(f"  🎯 适合: 日常办公、网页浏览、轻度编程")
            else:
                print(f"  🔸 级别: 基础 (8GB以下)")
                print(f"  🎯 适合: 基本文档处理、网页浏览")
                
        else:
            print("  ❌ 无法获取内存信息")
            
    except Exception as e:
        print(f"  ❌ 获取内存信息时出错: {e}")
    
    # 获取CPU信息
    print(f"\n⚡ CPU信息:")
    try:
        result = subprocess.run(
            ["sysctl", "-n", "machdep.cpu.brand_string"], 
            capture_output=True, 
            text=True
        )
        if result.returncode == 0:
            cpu_info = result.stdout.strip()
            print(f"  • {cpu_info}")
        else:
            print("  • 无法获取CPU详细信息")
    except Exception as e:
        print(f"  • CPU信息获取失败: {e}")
    
    print("\n" + "=" * 60)
    print("内存信息报告生成完成")
    
    return mem_gb if 'mem_gb' in locals() else None

if __name__ == "__main__":
    get_mac_memory_info()