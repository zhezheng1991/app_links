import sys
import os

# 切换到脚本目录
os.chdir("/skills/local/track-xianyu-price")

print("正在执行闲鱼搜索脚本...")

# 直接导入并执行脚本
sys.path.insert(0, '/skills/local/track-xianyu-price/scripts')

try:
    # 设置命令行参数
    import argparse
    
    # 直接调用脚本的主函数
    from xianyu_search import _main
    import asyncio
    
    # 模拟命令行参数
    class Args:
        query = "16G DDR4 内存条"
        max_results = 15
        timeout_ms = 30000
        headful = False
        json = False
    
    args = Args()
    
    # 执行搜索
    result = asyncio.run(_main())
    
    print(f"搜索完成，返回码: {result}")
    
except ImportError as e:
    print(f"导入失败: {e}")
    print("需要安装依赖包: playwright")
    
    # 尝试安装依赖
    print("正在安装依赖...")
    import subprocess
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "playwright"])
        print("依赖安装成功，请重新运行")
    except:
        print("依赖安装失败")
        
except Exception as e:
    print(f"执行搜索时出错: {e}")
    import traceback
    traceback.print_exc()