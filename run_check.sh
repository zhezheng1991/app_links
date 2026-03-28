#!/bin/bash

echo "运行系统环境检查脚本..."
echo ""

# 激活虚拟环境（如果存在）
if [ -d "/.venv" ]; then
    echo "激活虚拟环境..."
    source /.venv/bin/activate
fi

# 运行Python脚本
python3 /check_system_env.py

echo ""
echo "脚本执行完成。"