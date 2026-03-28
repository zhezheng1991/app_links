import sys
import os

os.chdir('/skills/local/track-xianyu-price')

# 检查依赖是否安装
try:
    import playwright
    print("✓ playwright 已安装")
except ImportError:
    print("✗ playwright 未安装")
    sys.exit(1)

# 检查脚本是否存在
if os.path.exists('./scripts/xianyu_search.py'):
    print("✓ 搜索脚本存在")
else:
    print("✗ 搜索脚本不存在")
    sys.exit(1)

print("\n所有检查通过，可以运行脚本")