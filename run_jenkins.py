import subprocess
import sys

print("🚀 开始执行 Jenkins 构建触发脚本...")
print("=" * 60)

# 直接运行脚本
cmd = [sys.executable, "/skills/local/trigger-jenkins-build/scripts/trigger_jenkins_build.py"]

print(f"执行命令: {' '.join(cmd)}")
print("目标作业: Mac-ArcGIS-Nova-Daily-Build")
print("=" * 60)

# 执行
result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)

print("\n📋 构建执行结果:")
print("-" * 40)
print(result.stdout)

if result.stderr:
    print("\n⚠️ 错误信息:")
    print(result.stderr)

print(f"\n返回码: {result.returncode}")

# 详细分析
print("\n🔍 详细分析:")
print("-" * 40)

if result.returncode == 0:
    output_lines = result.stdout.strip().split('\n')
    triggered = False
    
    for line in output_lines:
        if line.startswith('result:') and 'triggered' in line:
            if 'True' in line or 'triggered' in line:
                triggered = True
                print("✅ 构建触发成功")
            else:
                print("❌ 构建未触发")
        elif line.startswith('target:'):
            print(f"目标作业: {line[7:].strip()}")
        elif line.startswith('status:'):
            print(f"HTTP状态: {line[7:].strip()}")
        elif line.startswith('queue:'):
            print(f"队列位置: {line[6:].strip()}")
    
    if not triggered:
        print("⚠️ 构建状态需要进一步确认")
else:
    print("❌ 构建触发失败")
    print("可能原因:")
    print("  • 网络连接问题")
    print("  • 认证失败")
    print("  • Jenkins 服务器不可用")
    print("  • 证书验证失败")