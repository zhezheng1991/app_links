#!/usr/bin/env python3

import subprocess
import sys

# 运行直接内存检查脚本
result = subprocess.run([sys.executable, '/direct_memory_check.py'], 
                       capture_output=True, 
                       text=True)

print(result.stdout)
if result.stderr:
    print("错误信息:", result.stderr)