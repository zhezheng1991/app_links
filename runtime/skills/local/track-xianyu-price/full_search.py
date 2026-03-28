import subprocess
import sys
import os

def install_playwright():
    """安装Playwright"""
    print("正在安装Playwright...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "playwright"], 
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("✓ Playwright安装成功")
        return True
    except subprocess.CalledProcessError:
        print("✗ Playwright安装失败")
        return False

def install_chromium():
    """安装Chromium浏览器"""
    print("正在安装Chromium浏览器...")
    try:
        subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"], 
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("✓ Chromium安装成功")
        return True
    except subprocess.CalledProcessError:
        print("✗ Chromium安装失败")
        return False

def run_xianyu_search():
    """运行闲鱼搜索"""
    print("正在执行闲鱼搜索...")
    
    # 切换到脚本目录
    os.chdir("/skills/local/track-xianyu-price")
    
    try:
        # 运行搜索脚本
        result = subprocess.run([
            sys.executable, "./scripts/xianyu_search.py", 
            "--query", "16G DDR4 内存条", 
            "--max-results", "15"
        ], capture_output=True, text=True, timeout=120)
        
        print("\n" + "=" * 60)
        print("闲鱼搜索16G DDR4内存条价格结果")
        print("=" * 60)
        
        if result.stdout:
            print(result.stdout)
        
        if result.stderr:
            print("\n警告/错误信息:")
            print(result.stderr)
            
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print("搜索超时，可能需要更多时间")
        return False
    except Exception as e:
        print(f"运行搜索时出错: {e}")
        return False

def main():
    print("开始闲鱼价格搜索流程...")
    
    # 安装依赖
    if not install_playwright():
        return
        
    if not install_chromium():
        return
    
    # 运行搜索
    run_xianyu_search()

if __name__ == "__main__":
    main()