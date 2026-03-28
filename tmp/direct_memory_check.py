import subprocess

print("=== Mac系统内存信息报告 ===")
print("=" * 60)

# 获取内存大小
print("\n📊 内存容量信息:")
try:
    result = subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True)
    if result.returncode == 0:
        mem_bytes = int(result.stdout.strip())
        mem_gb = round(mem_bytes / (1024 ** 3), 2)
        mem_mb = round(mem_bytes / (1024 ** 2), 2)
        
        print(f"物理内存: {mem_gb} GB")
        print(f"换算为MB: {mem_mb} MB")
        print(f"字节表示: {mem_bytes:,} bytes")
        
        print("\n📈 内存容量评估:")
        if mem_gb >= 32:
            print("级别: ⭐ 优秀 (32GB及以上)")
            print("适合: 专业视频编辑、3D渲染、虚拟机集群")
        elif mem_gb >= 16:
            print("级别: ✅ 良好 (16GB-32GB)")
            print("适合: 软件开发、中等负载虚拟机、多媒体处理")
        elif mem_gb >= 8:
            print("级别: 🔶 标准 (8GB-16GB)")
            print("适合: 日常办公、网页浏览、轻度编程")
        else:
            print("级别: 🔸 基础 (8GB以下)")
            print("适合: 基本文档处理、网页浏览")
    else:
        print("❌ 无法获取内存信息")
except Exception as e:
    print(f"❌ 错误: {e}")

# 获取系统信息
print("\n🖥️ 系统信息:")
try:
    result = subprocess.run(["sw_vers"], capture_output=True, text=True)
    if result.returncode == 0:
        print(result.stdout)
    else:
        print("无法获取系统版本信息")
except Exception as e:
    print(f"系统信息获取失败: {e}")

# 获取CPU信息
print("⚡ CPU信息:")
try:
    result = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True)
    if result.returncode == 0:
        print(result.stdout.strip())
    else:
        print("无法获取CPU信息")
except Exception as e:
    print(f"CPU信息获取失败: {e}")

print("\n" + "=" * 60)
print("报告生成完成")