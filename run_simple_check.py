#!/usr/bin/env python3
import subprocess
import sys

print("执行简化版系统环境检查...")
print("=" * 60)

# 直接调用脚本
try:
    result = subprocess.run([sys.executable, "/simple_check.py"], 
                           capture_output=True, 
                           text=True,
                           timeout=30)
    
    print("输出结果:")
    print(result.stdout)
    
    if result.stderr:
        print("错误输出:")
        print(result.stderr)
        
    print(f"返回代码: {result.returncode}")
    
except subprocess.TimeoutExpired:
    print("脚本执行超时！")
except Exception as e:
    print(f"执行出错: {str(e)}")