import os

def count_md_files_chars():
    """统计当前目录下所有.md文件的总字符数"""
    # 获取脚本所在的目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)  # 切换到脚本所在目录
    
    total_chars = 0
    md_files = []
    
    current_dir = os.getcwd()
    print(f"当前工作目录: {current_dir}")
    print()
    
    # 后面的代码保持不变...
    for filename in os.listdir('.'):
        if filename.endswith('.md'):
            md_files.append(filename)
    
    if not md_files:
        print("当前目录下没有找到 .md 文件")
        return
    
    md_files.sort()
    print("各文件字符数统计:")
    print("-" * 30)
    
    for filename in md_files:
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                content = file.read()
                file_chars = len(content)
                total_chars += file_chars
                print(f"{filename}: {file_chars:,} 字符")
        except Exception as e:
            print(f"{filename}: 读取错误 - {e}")
    
    print("-" * 30)
    print(f"总字符数: {total_chars:,}")

if __name__ == "__main__":
    count_md_files_chars()