import subprocess
import sys

print("🚀 开始执行 Jenkins 构建触发...")
print("=" * 60)
print("目标作业: Mac-ArcGIS-Nova-Daily-Build")
print("Jenkins URL: https://earth-build.esri.com:8080/job/Mac-ArcGIS-Nova-Daily-Build/")
print("构建模式: 直接触发（无 dry-run）")
print("=" * 60)

# 执行构建脚本
result = subprocess.run(
    [sys.executable, "/skills/local/trigger-jenkins-build/scripts/trigger_jenkins_build.py"],
    capture_output=True,
    text=True
)

print("\n📋 构建执行结果:")
print("-" * 40)
print("标准输出:")
print(result.stdout)

if result.stderr:
    print("错误输出:")
    print(result.stderr)

print(f"\n返回码: {result.returncode}")

# 分析结果
print("\n🔍 结果分析:")
print("-" * 40)

if result.returncode == 0:
    if "triggered" in result.stdout and "True" in result.stdout:
        print("✅ 构建触发成功!")
        print("✅ Jenkins 作业已成功加入构建队列")
        
        # 提取详细信息
        lines = result.stdout.split('\n')
        for line in lines:
            if line.startswith('target:'):
                print(f"目标作业: {line.replace('target:', '').strip()}")
            elif line.startswith('action:'):
                print(f"触发模式: {line.replace('action:', '').strip()}")
            elif line.startswith('result:'):
                print(f"触发结果: {line.replace('result:', '').strip()}")
            elif line.startswith('status:'):
                print(f"HTTP状态: {line.replace('status:', '').strip()}")
            elif line.startswith('queue:'):
                print(f"队列位置: {line.replace('queue:', '').strip()}")
    else:
        print("⚠️  构建状态需要进一步确认")
else:
    print("❌ 构建触发失败!")
    print("可能的原因:")
    print("  • 网络连接问题")
    print("  • 认证信息错误")
    print("  • Jenkins 服务器不可用")
    print("  • 证书验证问题")

print("\n📝 建议:")
print("  • 检查 Jenkins 服务器状态")
print("  • 确认认证凭据有效性")
print("  • 查看 Jenkins 作业配置")