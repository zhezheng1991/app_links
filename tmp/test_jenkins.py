import os
import sys

# 切换到技能目录
os.chdir('/skills/local/trigger-jenkins-build')

# 直接运行脚本
sys.path.insert(0, 'scripts')

import trigger_jenkins_build

print("开始执行 Jenkins Nova 项目构建...")
print("=" * 60)

# 捕获标准输出
import io
from contextlib import redirect_stdout, redirect_stderr

output_buffer = io.StringIO()
error_buffer = io.StringIO()

with redirect_stdout(output_buffer), redirect_stderr(error_buffer):
    return_code = trigger_jenkins_build.main()

output = output_buffer.getvalue()
errors = error_buffer.getvalue()

print("构建结果:")
print("-" * 40)
print(output)

if errors:
    print("\n错误信息:")
    print("-" * 40)
    print(errors)

print(f"\n返回代码: {return_code}")

sys.exit(return_code)