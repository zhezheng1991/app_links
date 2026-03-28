import subprocess
import sys

def install_dependencies():
    print("正在安装依赖包...")
    
    # 安装requirements.txt中的依赖
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("依赖包安装成功")
    except subprocess.CalledProcessError as e:
        print(f"依赖包安装失败: {e}")
        return False
    
    # 安装Playwright浏览器
    print("正在安装Playwright浏览器...")
    try:
        subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
        print("Playwright浏览器安装成功")
    except subprocess.CalledProcessError as e:
        print(f"Playwright浏览器安装失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    if install_dependencies():
        print("所有依赖安装完成")
    else:
        print("依赖安装过程中出现问题")