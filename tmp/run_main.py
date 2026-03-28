import sys
import os

# 添加脚本路径
sys.path.insert(0, '/skills/local/get-mac-system-info/scripts')

print("正在执行系统信息收集脚本...")
print("-" * 50)

# 导入并执行主函数
from main import main

# 重定向输出到变量
import io
from contextlib import redirect_stdout

output = io.StringIO()
with redirect_stdout(output):
    main()

result = output.getvalue()
print("脚本执行成功，原始输出如下：")
print(result)