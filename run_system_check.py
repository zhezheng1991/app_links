#!/usr/bin/env python3
import sys
sys.path.insert(0, '/')

# 导入并执行系统检查
from check_system_env import main

print("开始执行系统环境检查...")
print("=" * 60)

# 执行主函数
result = main()

print("\n检查完成！")
print("=" * 60)

# 读取生成的报告文件
print("\n正在读取生成的报告文件...")
try:
    with open('/system_env_report.txt', 'r') as f:
        report = f.read()
        print("\n系统环境检查报告:")
        print("=" * 60)
        print(report)
except FileNotFoundError:
    print("错误: 报告文件未生成")

print("\n主要检查结果:")
print(f"- 操作系统类型: {result.get('os_type', 'unknown')}")
print(f"- Python版本: {result.get('python_version', 'unknown')}")
print(f"- Shell支持状态: {'可用' if result.get('shell_support', {}).get('subprocess_test') == 'success' else '受限'}")