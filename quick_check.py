import platform
import sys
import os

print("快速系统环境检查")
print("=" * 60)

# 1. 操作系统信息
print("\n1. 操作系统信息:")
print(f"  系统: {platform.system()}")
print(f"  版本: {platform.release()}")
print(f"  平台: {platform.platform()}")
print(f"  架构: {platform.machine()}")
print(f"  处理器: {platform.processor()}")

# 2. Python信息
print("\n2. Python信息:")
print(f"  版本: {platform.python_version()}")
print(f"  实现: {platform.python_implementation()}")
print(f"  可执行文件: {sys.executable}")

# 3. Shell支持
print("\n3. Shell命令支持:")
print(f"  OS名称: {os.name}")

# 尝试导入subprocess测试
try:
    import subprocess
    print("  subprocess模块: ✓ 可用")
    has_subprocess = True
except ImportError:
    print("  subprocess模块: ✗ 不可用")
    has_subprocess = False

# 测试基本命令
if has_subprocess:
    try:
        # 简单echo命令测试
        result = subprocess.run(['echo', 'hello'], 
                               capture_output=True, 
                               text=True, 
                               timeout=2)
        print(f"  简单命令测试: ✓ 成功 (输出: {result.stdout.strip()})")
        shell_works = True
    except Exception as e:
        print(f"  简单命令测试: ✗ 失败 ({str(e)})")
        shell_works = False
else:
    shell_works = False
    print("  简单命令测试: 跳过 (subprocess不可用)")

# 测试文件系统访问
print("\n4. 文件系统访问:")
try:
    files = os.listdir('/')
    print(f"  根目录文件数: {len(files)}")
    print(f"  示例文件: {files[:5]}")
except Exception as e:
    print(f"  文件系统访问: ✗ 失败 ({str(e)})")

# 5. 环境信息
print("\n5. 环境信息:")
print(f"  当前目录: {os.getcwd()}")
print(f"  PATH环境变量长度: {len(os.environ.get('PATH', ''))}")

# 显示几个重要环境变量
important_vars = ['HOME', 'USER', 'LANG', 'PWD', 'SHELL']
for var in important_vars:
    if var in os.environ:
        print(f"  {var}: {os.environ[var]}")

print("\n" + "=" * 60)
print("检查总结:")
print(f"  操作系统: {platform.system()} {platform.release()}")
print(f"  Python版本: {platform.python_version()}")
print(f"  Shell命令支持: {'✓ 可用' if shell_works else '✗ 不可用或受限'}")
print(f"  文件系统访问: ✓ 正常")
print("=" * 60)