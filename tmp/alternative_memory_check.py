import subprocess
import platform
import socket

def get_memory_info_direct():
    """直接使用系统命令获取内存信息"""
    print("=== 直接获取Mac系统内存信息 ===")
    print("=" * 60)
    
    # 获取系统基本信息
    print(f"🖥️  系统信息:")
    print(f"  • 主机名: {socket.gethostname()}")
    print(f"  • 系统平台: {platform.platform()}")
    print(f"  • 处理器架构: {platform.machine()}")
    print(f"  • Python版本: {platform.python_version()}")
    
    print("\n💾 内存信息获取:")
    
    # 方法1: 使用sysctl获取物理内存
    try:
        result = subprocess.run(
            ["sysctl", "-n", "hw.memsize"], 
            capture_output=True, 
            text=True
        )
        if result.returncode == 0:
            mem_bytes = int(result.stdout.strip())
            mem_gb = round(mem_bytes / (1024 ** 3), 2)
            mem_mb = round(mem_bytes / (1024 ** 2), 2)
            
            print(f"  ✅ 物理内存大小:")
            print(f"     • {mem_gb} GB")
            print(f"     • {mem_mb} MB")
            print(f"     • {mem_bytes:,} bytes")
            
            # 内存评估
            print(f"\n📈 内存容量评估:")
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
            print("  ❌ 无法通过sysctl获取内存信息")
            
    except Exception as e:
        print(f"  ❌ sysctl命令执行失败: {e}")
    
    # 方法2: 使用system_profiler获取更详细的内存信息
    print(f"\n🔍 详细内存信息:")
    try:
        result = subprocess.run(
            ["system_profiler", "SPMemoryDataType"], 
            capture_output=True, 
            text=True
        )
        if result.returncode == 0:
            # 提取关键内存信息
            lines = result.stdout.split('\n')
            memory_lines = [line for line in lines if 'Memory' in line or 'Size' in line or 'Type' in line]
            
            if memory_lines:
                print("  ✅ 内存详细信息:")
                for line in memory_lines[:10]:  # 只显示前10行关键信息
                    if line.strip():
                        print(f"     • {line.strip()}")
            else:
                print("  ℹ️  无法从system_profiler提取详细内存信息")
        else:
            print("  ❌ system_profiler命令执行失败")
            
    except Exception as e:
        print(f"  ❌ system_profiler命令执行失败: {e}")
    
    # 方法3: 获取CPU信息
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

if __name__ == "__main__":
    get_memory_info_direct()