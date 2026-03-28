import subprocess
import sys

print("🔧 测试执行 Jenkins 构建脚本...")
print("=" * 60)

# 检查脚本是否存在
import os
if os.path.exists("/skills/local/trigger-jenkins-build/scripts/trigger_jenkins_build.py"):
    print("✅ 脚本文件存在")
else:
    print("❌ 脚本文件不存在")
    sys.exit(1)

# 执行脚本
cmd = [sys.executable, "/skills/local/trigger-jenkins-build/scripts/trigger_jenkins_build.py"]
print(f"执行: {' '.join(cmd)}")
print("=" * 60)

result = subprocess.run(cmd, capture_output=True, text=True)

print("\n📋 输出结果:")
print("-" * 40)
print("标准输出:")
print(result.stdout)
print("\n错误输出:")
print(result.stderr)
print(f"\n返回码: {result.returncode}")

# 分析
if result.returncode == 0:
    print("\n✅ 脚本执行成功")
    if "triggered" in result.stdout:
        print("✅ 构建已触发")
    else:
        print("⚠️  构建状态未知")
else:
    print("\n❌ 脚本执行失败")