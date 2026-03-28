#!/usr/bin/env python3
import subprocess
import sys

def execute_system_check():
    """执行系统环境检查脚本"""
    try:
        print("正在执行系统环境检查脚本...")
        print("=" * 60)
        
        # 使用subprocess运行脚本并捕获输出
        result = subprocess.run(
            [sys.executable, '/check_system_env.py'],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            print("脚本执行成功！")
            print("=" * 60)
            print(result.stdout)
            
            # 检查是否生成了报告文件
            try:
                with open('/system_env_report.txt', 'r') as f:
                    report_content = f.read()
                    print("\n报告文件内容:")
                    print("=" * 60)
                    print(report_content)
            except FileNotFoundError:
                print("警告: 未找到报告文件")
                
        else:
            print(f"脚本执行失败，返回码: {result.returncode}")
            print("标准输出:")
            print(result.stdout)
            print("标准错误:")
            print(result.stderr)
            
    except subprocess.TimeoutExpired:
        print("脚本执行超时")
    except Exception as e:
        print(f"执行过程中出错: {str(e)}")

if __name__ == "__main__":
    execute_system_check()