#!/usr/bin/env python3

import sys
import subprocess

print("执行最小化系统环境检查...")
print("=" * 60)

try:
    # 直接运行脚本
    result = subprocess.run(
        [sys.executable, "/minimal_check.py"],
        capture_output=True,
        text=True,
        timeout=10
    )
    
    print("标准输出:")
    print(result.stdout)
    
    if result.stderr:
        print("\n错误输出:")
        print(result.stderr)
        
    print(f"返回代码: {result.returncode}")
    
except Exception as e:
    print(f"执行出错: {str(e)}")
    import traceback
    traceback.print_exc()