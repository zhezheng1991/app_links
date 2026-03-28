import subprocess
import sys

print("🚀 正在触发 Jenkins 构建任务...")
print("目标作业: Mac-ArcGIS-Nova-Daily-Build")
print("URL: https://earth-build.esri.com:8080/job/Mac-ArcGIS-Nova-Daily-Build/")
print("模式: 直接构建（无 dry-run）")
print("-" * 50)

# 直接运行脚本
result = subprocess.run(
    [sys.executable, "/skills/local/trigger-jenkins-build/scripts/trigger_jenkins_build.py"],
    capture_output=True,
    text=True
)

print("\n=== 构建执行结果 ===")
print(result.stdout)
if result.stderr:
    print("错误信息:")
    print(result.stderr)

print(f"\n返回码: {result.returncode}")

# 解析结果
if result.returncode == 0:
    print("\n✅ 构建触发成功!")
    if "triggered" in result.stdout and "True" in result.stdout:
        print("✅ Jenkins 作业已成功加入构建队列")
    else:
        print("⚠️  构建状态需要进一步确认")
else:
    print("\n❌ 构建触发失败!")
    print("请检查网络连接、认证信息或 Jenkins 服务器状态")