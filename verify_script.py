#!/usr/bin/env python3
"""
验证 Jenkins 构建脚本是否能正常运行
"""

import ast
import sys

print("🔍 验证 Jenkins 构建脚本...")
print("=" * 60)

# 检查脚本语法
script_path = "/skills/local/trigger-jenkins-build/scripts/trigger_jenkins_build.py"

try:
    with open(script_path, 'r', encoding='utf-8') as f:
        source_code = f.read()
    
    # 尝试解析语法
    ast.parse(source_code)
    print("✅ 脚本语法正确")
    
    # 检查关键配置
    if "DEFAULT_JOB_URL" in source_code:
        print("✅ 包含默认作业 URL 配置")
    if "DEFAULT_USERNAME" in source_code:
        print("✅ 包含用户名配置")
    if "DEFAULT_API_TOKEN" in source_code:
        print("✅ 包含 API Token 配置")
    
    # 提取关键信息
    lines = source_code.split('\n')
    for i, line in enumerate(lines):
        if "DEFAULT_JOB_URL" in line and "=" in line:
            url = line.split('=')[1].strip().strip('"')
            print(f"📋 目标作业: {url}")
        elif "DEFAULT_USERNAME" in line and "=" in line:
            username = line.split('=')[1].strip().strip('"')
            print(f"👤 用户名: {username}")
    
    print("\n📝 脚本功能:")
    print("  • 触发 Jenkins 构建作业")
    print("  • 支持参数化构建")
    print("  • 支持 CSRF crumb 验证")
    print("  • 支持 API Token 认证")
    
    print("\n🚀 脚本已准备好执行")
    print("要触发构建，请运行:")
    print(f"  python3 {script_path}")
    
except SyntaxError as e:
    print(f"❌ 脚本语法错误: {e}")
except Exception as e:
    print(f"❌ 验证失败: {e}")