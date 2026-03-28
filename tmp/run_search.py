import subprocess
import os

os.chdir('/skills/local/track-xianyu-price')
result = subprocess.run([
    'python', './scripts/xianyu_search.py', 
    '--query', '16G DDR4 内存条', 
    '--max-results', '15'
], capture_output=True, text=True)

print("STDOUT:")
print(result.stdout)
print("\nSTDERR:")
print(result.stderr)
print("\nReturn code:", result.returncode)