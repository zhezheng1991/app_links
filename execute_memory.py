#!/usr/bin/env python3

import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, '/')

# 导入内存检查模块
from get_memory_report import get_detailed_memory_report

# 执行内存检查
print("正在获取内存信息...")
result = get_detailed_memory_report()

# 输出结果摘要
if 'error' not in result:
    print(f"\n内存信息摘要:")
    print(f"- 总内存: {result['total_memory_gb']:.2f} GB")
    print(f"- 可用内存: {result['available_memory_gb']:.2f} GB")
    print(f"- 内存使用率: {result['memory_usage_percent']}%")
    print(f"- 交换空间: {result['swap_total_gb']:.2f} GB")
    print(f"- 内存状态: {result['status']}")
else:
    print(f"错误: {result['error']}")