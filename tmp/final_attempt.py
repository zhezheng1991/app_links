import sys
import os

# 切换到脚本目录
os.chdir('/skills/local/track-xianyu-price')

# 直接尝试导入并运行
sys.path.insert(0, '.')
sys.path.insert(0, './scripts')

print("正在尝试运行闲鱼搜索脚本...")

try:
    # 尝试导入
    from scripts.xianyu_search import main
    
    # 设置命令行参数
    sys.argv = ['xianyu_search.py', '--query', '16G DDR4 内存条', '--max-results', '15']
    
    print("开始执行搜索...")
    main()
    
except ImportError as e:
    print(f"导入失败: {e}")
    print("\n需要安装依赖包。尝试安装...")
    
    try:
        import subprocess
        print("安装playwright...")
        result = subprocess.run([sys.executable, "-m", "pip", "install", "playwright"], 
                              capture_output=True, text=True)
        print("安装输出:", result.stdout)
        if result.stderr:
            print("安装错误:", result.stderr)
        
        if result.returncode == 0:
            print("安装成功，尝试安装浏览器...")
            result2 = subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], 
                                  capture_output=True, text=True)
            print("浏览器安装输出:", result2.stdout)
            if result2.stderr:
                print("浏览器安装错误:", result2.stderr)
            
            if result2.returncode == 0:
                print("所有依赖安装完成，请重新运行搜索")
            else:
                print("浏览器安装失败")
        else:
            print("依赖安装失败")
    except Exception as install_error:
        print(f"安装过程中出错: {install_error}")
        
except Exception as e:
    print(f"执行过程中出错: {e}")
    import traceback
    traceback.print_exc()