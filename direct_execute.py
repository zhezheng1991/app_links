import subprocess
import sys

print("🚀 开始执行 Jenkins 构建触发...")
print("=" * 60)

# 使用 subprocess 直接运行
cmd = [sys.executable, "/skills/local/trigger-jenkins-build/scripts/trigger_jenkins_build.py"]

print(f"执行命令: {' '.join(cmd)}")
print("=" * 60)

# 执行并捕获输出
result = subprocess.run(cmd, capture_output=True, text=True)

print("\n📋 构建执行结果:")
print("-" * 40)
print(result.stdout)

if result.stderr:
    print("\n⚠️ 错误信息:")
    print(result.stderr)

print(f"\n返回码: {result.returncode}")

# 分析结果
if result.returncode == 0:
    print("\n✅ 构建触发成功!")
else:
    print("\n❌ 构建触发失败!")