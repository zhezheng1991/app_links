#!/usr/bin/env python3
import sys
import os

# 切换到技能目录
os.chdir('/skills/local/trigger-jenkins-build')

# 直接导入并运行脚本
sys.path.insert(0, '.')

import scripts.trigger_jenkins_build as build_script

print("开始执行 Jenkins Nova 项目 Mac 包构建...")
print("=" * 60)

# 运行构建脚本
result_code = build_script.main()

print(f"\n构建完成，返回代码: {result_code}")
sys.exit(result_code)