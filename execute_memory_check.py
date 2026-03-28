#!/usr/bin/env python3

import sys
sys.path.insert(0, '/')

from memory_check import get_memory_info, format_memory_report

print("正在获取内存信息...")
memory_info = get_memory_info()

if 'error' in memory_info:
    print(f"获取内存信息时出错: {memory_info['error']}")
else:
    report = format_memory_report(memory_info)
    print(report)
    
    # 保存报告到文件
    with open('/memory_report.txt', 'w') as f:
        f.write(report)
    print("\n报告已保存到: /memory_report.txt")