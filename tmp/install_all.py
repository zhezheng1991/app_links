import subprocess
import sys
import os

os.chdir("/skills/local/track-xianyu-price")

def install_dependencies():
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
        else:
            print(f"依赖包安装失败，返回码: {result.returncode}")
            return False
    except Exception as e:
        print(f"依赖包安装异常: {e}")
        return False
    
    # 安装Playwright浏览器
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
        else:
            print(f"Playwright浏览器安装失败，返回码: {result.returncode}")
            return False
    except Exception as e:
        print(f"浏览器安装异常: {e}")
        return False
    
    return True

if __name__ == "__main__":
    if install_dependencies():
        print("所有依赖安装完成")
    else:
        print("依赖安装过程中出现问题")