import subprocess
import sys

print("🚀 开始执行 Jenkins 构建触发脚本...")
print("=" * 60)
print("目标作业: Mac-ArcGIS-Nova-Daily-Build")
print("Jenkins URL: https://earth-build.esri.com:8080/job/Mac-ArcGIS-Nova-Daily-Build/")
print("=" * 60)

# 执行构建脚本
cmd = [sys.executable, "/skills/local/trigger-jenkins-build/scripts/trigger_jenkins_build.py"]

try:
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    
    print("\n📋 构建执行结果:")
    print("-" * 40)
    print(result.stdout)
    
    if result.stderr:
        print("\n⚠️ 错误信息:")
        print(result.stderr)
    
    print(f"\n返回码: {result.returncode}")
    
    # 解析结果
    print("\n🔍 结果分析:")
    print("-" * 40)
    
    if result.returncode == 0:
        output_lines = result.stdout.strip().split('\n')
        build_triggered = False
        
        for line in output_lines:
            if line.startswith('result:') and 'triggered' in line:
                if 'True' in line:
                    build_triggered = True
                    print("✅ 构建触发成功")
                else:
                    print("❌ 构建未触发")
            elif line.startswith('target:'):
                print(f"目标作业: {line[7:].strip()}")
            elif line.startswith('action:'):
                print(f"触发模式: {line[7:].strip()}")
            elif line.startswith('status:'):
                status = line[7:].strip()
                print(f"HTTP状态: {status}")
                if status == '201':
                    print("  → 构建已成功创建")
                elif status == '302':
                    print("  → 构建已重定向到队列")
            elif line.startswith('queue:'):
                queue_url = line[6:].strip()
                print(f"队列位置: {queue_url}")
                if queue_url:
                    print("  → 构建已加入队列，等待执行")
        
        if build_triggered:
            print("\n🎉 构建任务已成功触发!")
            print("请访问 Jenkins 控制台查看构建进度")
        else:
            print("\n⚠️ 构建状态需要进一步确认")
    else:
        print("❌ 构建触发失败")
        print("\n🔧 故障排除建议:")
        print("  • 检查网络连接")
        print("  • 验证 Jenkins 服务器状态")
        print("  • 确认认证凭据有效性")
        print("  • 检查防火墙和代理设置")
        
except subprocess.TimeoutExpired:
    print("\n⏰ 构建执行超时")
    print("Jenkins 服务器响应时间过长")
except Exception as e:
    print(f"\n💥 执行异常: {e}")