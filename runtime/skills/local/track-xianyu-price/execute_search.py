import sys
import os

# 添加脚本目录到Python路径
sys.path.append('/skills/local/track-xianyu-price/scripts')

try:
    # 模拟命令行参数
    sys.argv = ['xianyu_search.py', '--query', '16G DDR4 内存条', '--max-results', '15']
    
    # 导入并运行主函数
    from xianyu_search import main
    
    print("正在运行闲鱼搜索...")
    result = main()
    
    if result == 0:
        print("搜索完成")
    else:
        print(f"搜索失败，返回码: {result}")
        
except ImportError as e:
    print(f"导入失败，需要安装依赖: {e}")
    print("请先运行: pip install playwright")
    print("然后运行: python -m playwright install chromium")
except Exception as e:
    print(f"运行搜索时出错: {e}")