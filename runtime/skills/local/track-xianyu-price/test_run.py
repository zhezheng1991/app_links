import sys
import os

# 添加脚本目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'scripts'))

try:
    # 尝试导入搜索脚本
    from xianyu_search import main
    print("脚本导入成功，可以运行")
    
    # 模拟命令行参数
    sys.argv = ['xianyu_search.py', '--query', '16G DDR4 内存条', '--max-results', '15']
    
    # 运行搜索
    main()
    
except ImportError as e:
    print(f"导入失败: {e}")
    print("需要安装依赖包")
except Exception as e:
    print(f"运行失败: {e}")