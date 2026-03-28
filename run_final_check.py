import sys
import os

# 尝试直接导入并运行检查
try:
    sys.path.insert(0, '/')
    import final_check
    
    print("开始执行最终系统环境检查...")
    print("-" * 60)
    
    # 直接调用主函数
    results = final_check.main()
    key_info = final_check.print_report(results)
    
    print("\n检查完成！")
    print(f"操作系统: {key_info['os_type']}")
    print(f"Python版本: {key_info['python_version']}")
    print(f"Shell支持: {'是' if key_info['shell_support'] else '否'}")
    
except Exception as e:
    print(f"执行检查时出错: {str(e)}")
    import traceback
    traceback.print_exc()