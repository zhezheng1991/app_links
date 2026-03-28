#!/bin/bash
cd /skills/local/track-xianyu-price/

# 安装依赖
python install_deps.py

# 运行搜索脚本
python ./scripts/xianyu_search.py --query "16G DDR4 内存条" --max-results 15