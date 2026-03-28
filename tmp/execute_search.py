import sys
import os
sys.path.insert(0, '/skills/local/track-xianyu-price')
os.chdir('/skills/local/track-xianyu-price')

# Execute the search script
from scripts.xianyu_search import main

if __name__ == "__main__":
    sys.argv = ['xianyu_search.py', '--query', '16G DDR4 内存条', '--max-results', '15']
    main()