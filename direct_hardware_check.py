#!/usr/bin/env python3

import platform
import multiprocessing

print("正在收集本地设备硬件信息...")
print()

# 获取系统信息
system_info = {
    'platform': platform.platform(),
    'system': platform.system(),
    'release': platform.release(),
    'version': platform.version(),
    'machine': platform.machine(),
    'processor': platform.processor(),
    'architecture': platform.architecture()[0],
    'hostname': platform.node(),
    'cpu_count': multiprocessing.cpu_count()
}

print("=== 硬件信息汇总 ===")
print()

print("CPU信息:")
print(f"  • 处理器: {system_info['processor']}")
print(f"  • 核心数: {system_info['cpu_count']} 核")
print(f"  • 架构: {system_info['machine']}")
print()

print("操作系统信息:")
print(f"  • 系统平台: {system_info['platform']}")
print(f"  • 系统类型: {system_info['system']}")
print(f"  • 系统版本: {system_info['release']}")
print(f"  • 架构位数: {system_info['architecture']}")
print()

print("其他信息:")
print(f"  • 主机名: {system_info['hostname']}")
print()

print("注意: 由于当前环境限制，无法直接执行 sysctl、sw_vers、uname 等系统命令。")
print("以上信息是通过Python的platform模块获取的系统基本信息。")
print()

print("如果您需要更详细的硬件信息，建议直接在您的macOS终端中运行以下命令:")
print("  sysctl -n machdep.cpu.brand_string")
print("  sysctl -n hw.ncpu")
print("  sw_vers")
print("  uname -a")
print("  sysctl -n hw.memsize")