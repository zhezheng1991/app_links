import subprocess
import platform
import socket
import json

def get_mac_memory_report():
    """生成Mac系统内存信息详细报告"""
    print("🔍 正在获取Mac系统内存信息...")
    print("=" * 70)
    
    report = {}
    
    # 1. 系统基本信息
    print("\n🖥️  SYSTEM INFORMATION")
    print("-" * 40)
    
    hostname = socket.gethostname()
    system_platform = platform.platform()
    processor_arch = platform.machine()
    
    print(f"Hostname: {hostname}")
    print(f"Platform: {system_platform}")
    print(f"Architecture: {processor_arch}")
    
    report['hostname'] = hostname
    report['platform'] = system_platform
    report['architecture'] = processor_arch
    
    # 2. 获取内存信息
    print("\n💾 MEMORY INFORMATION")
    print("-" * 40)
    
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
            
            print(f"Physical Memory: {mem_gb} GB ({mem_mb} MB)")
            print(f"Memory in Bytes: {mem_bytes:,}")
            
            report['memory_gb'] = mem_gb
            report['memory_mb'] = mem_mb
            report['memory_bytes'] = mem_bytes
            
            # 内存评估
            print(f"\n📊 MEMORY CAPACITY ASSESSMENT")
            print("-" * 40)
            
            if mem_gb >= 32:
                assessment = "EXCELLENT"
                usage = "Professional video editing, 3D rendering, VM clusters"
                print(f"Rating: ⭐ {assessment} (32GB+)")
            elif mem_gb >= 16:
                assessment = "GOOD"
                usage = "Software development, medium VM workloads, multimedia"
                print(f"Rating: ✅ {assessment} (16GB-32GB)")
            elif mem_gb >= 8:
                assessment = "STANDARD"
                usage = "Daily office work, web browsing, light programming"
                print(f"Rating: 🔶 {assessment} (8GB-16GB)")
            else:
                assessment = "BASIC"
                usage = "Basic document processing, web browsing"
                print(f"Rating: 🔸 {assessment} (<8GB)")
            
            print(f"Recommended Usage: {usage}")
            
            report['memory_assessment'] = assessment
            report['recommended_usage'] = usage
            
        else:
            print("❌ Failed to get memory info via sysctl")
            
    except Exception as e:
        print(f"❌ Error getting memory info: {e}")
    
    # 3. 获取CPU信息
    print(f"\n⚡ CPU INFORMATION")
    print("-" * 40)
    
    try:
        result = subprocess.run(
            ["sysctl", "-n", "machdep.cpu.brand_string"], 
            capture_output=True, 
            text=True
        )
        if result.returncode == 0:
            cpu_info = result.stdout.strip()
            print(f"CPU: {cpu_info}")
            report['cpu'] = cpu_info
        else:
            print("CPU: Unable to get detailed info")
    except Exception as e:
        print(f"CPU: Error - {e}")
    
    # 4. 获取系统版本
    print(f"\n📱 SYSTEM VERSION")
    print("-" * 40)
    
    try:
        result = subprocess.run(
            ["sw_vers"], 
            capture_output=True, 
            text=True
        )
        if result.returncode == 0:
            print(result.stdout)
            report['system_version'] = result.stdout.strip()
        else:
            print("Unable to get system version")
    except Exception as e:
        print(f"Error getting system version: {e}")
    
    # 5. 总结报告
    print(f"\n" + "=" * 70)
    print("📋 MEMORY REPORT SUMMARY")
    print("=" * 70)
    
    if 'memory_gb' in report:
        print(f"\n✅ Memory Capacity: {report['memory_gb']} GB")
        print(f"✅ Assessment: {report['memory_assessment']}")
        print(f"✅ Recommended: {report['recommended_usage']}")
    else:
        print("\n❌ Memory information not available")
    
    print(f"\n✅ Hostname: {report.get('hostname', 'N/A')}")
    print(f"✅ Platform: {report.get('platform', 'N/A')}")
    print(f"✅ CPU: {report.get('cpu', 'N/A')}")
    
    print(f"\n" + "=" * 70)
    print("Report generation completed! 🎉")
    
    return report

if __name__ == "__main__":
    get_mac_memory_report()