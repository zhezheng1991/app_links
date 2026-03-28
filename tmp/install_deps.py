import subprocess
import sys

print("检查并安装依赖包...")

try:
    # 尝试安装playwright
    result = subprocess.run([
        sys.executable, '-m', 'pip', 'install', 'playwright>=1.52,<2'
    ], capture_output=True, text=True)
    
    print("=== 安装输出 ===")
    print(result.stdout)
    print("\n=== 安装错误 ===")
    print(result.stderr)
    print(f"\n=== 返回码: {result.returncode} ===")
    
    if result.returncode == 0:
        print("\n安装成功，现在安装浏览器...")
        # 安装浏览器
        result2 = subprocess.run([
            sys.executable, '-m', 'playwright', 'install'
        ], capture_output=True, text=True)
        
        print("=== 浏览器安装输出 ===")
        print(result2.stdout)
        print("\n=== 浏览器安装错误 ===")
        print(result2.stderr)
        
except Exception as e:
    print(f"安装过程中出错: {e}")