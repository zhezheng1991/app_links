import subprocess
import sys
import os

def install_dependencies():
    """安装必要的依赖包"""
    print("正在安装依赖包...")
    
    # 安装requirements.txt中的依赖
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                              capture_output=True, text=True)
        print("依赖包安装输出:")
        print(result.stdout)
        if result.stderr:
            print("依赖包安装错误:")
            print(result.stderr)
        if result.returncode == 0:
            print("依赖包安装成功")
            return True
        else:
            print(f"依赖包安装失败，返回码: {result.returncode}")
            return False
    except Exception as e:
        print(f"依赖包安装异常: {e}")
        return False
    
def install_browsers():
    """安装Playwright浏览器"""
    print("正在安装Playwright浏览器...")
    try:
        result = subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], 
                              capture_output=True, text=True)
        print("浏览器安装输出:")
        print(result.stdout)
        if result.stderr:
            print("浏览器安装错误:")
            print(result.stderr)
        if result.returncode == 0:
            print("Playwright浏览器安装成功")
            return True
        else:
            print(f"Playwright浏览器安装失败，返回码: {result.returncode}")
            return False
    except Exception as e:
        print(f"浏览器安装异常: {e}")
        return False

def run_search():
    """运行闲鱼搜索脚本"""
    print("正在运行闲鱼搜索脚本...")
    
    # 切换到脚本目录
    os.chdir("/skills/local/track-xianyu-price")
    
    # 运行搜索脚本
    try:
        result = subprocess.run([
            sys.executable, "./scripts/xianyu_search.py", 
            "--query", "16G DDR4 内存条", 
            "--max-results", "15"
        ], capture_output=True, text=True, timeout=120)
        
        print("=" * 50)
        print("搜索结果:")
        print("=" * 50)
        
        if result.stdout:
            print(result.stdout)
        
        if result.stderr:
            print("错误信息:")
            print(result.stderr)
            
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print("搜索超时，可能需要更多时间")
        return False
    except Exception as e:
        print(f"运行脚本时出错: {e}")
        return False

if __name__ == "__main__":
    # 安装依赖
    if install_dependencies():
        # 安装浏览器
        if install_browsers():
            # 运行搜索
            run_search()
        else:
            print("浏览器安装失败，无法继续")
    else:
        print("依赖安装失败，无法继续")