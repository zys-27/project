#!/usr/bin/env python3
"""
YOLO项目框架搭建脚本
运行: python setup_project.py
"""

import os
from pathlib import Path

PROJECT_NAME = "yolo_auto_detection"

# 需要创建的目录结构
DIRECTORIES = [
    "src",
    "models",
    "data/input/images",
    "data/input/videos",
    "data/output",
    "configs",
    "logs"
]

# 需要创建的空文件（含占位内容）
FILES = {
    "src/__init__.py": "",
    "src/main.py": "# 主程序入口\n",
    "src/camera.py": "# 相机模块\n",
    "src/detector.py": "# YOLO检测模块\n",
    "src/utils.py": "# 工具函数\n",
    "configs/config.yaml": "# 配置文件\n",
    "requirements.txt": "# Python依赖包列表\n",
    "README.md": "# YOLO自动检测项目\n",
    ".gitignore": """__pycache__/
*.pyc
data/output/
logs/
*.log
.DS_Store
"""
}

def create_structure():
    """创建项目框架"""
    root = Path(PROJECT_NAME)
    root.mkdir(exist_ok=True)
    os.chdir(root)
    
    print(f"📁 正在创建项目: {PROJECT_NAME}")
    
    # 创建目录
    for dir_path in DIRECTORIES:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"  ✅ 创建目录: {dir_path}")
    
    # 创建文件
    for file_path, content in FILES.items():
        Path(file_path).write_text(content, encoding='utf-8')
        print(f"  ✅ 创建文件: {file_path}")
    
    print("\n" + "="*50)
    print("🎉 项目框架搭建完成！")
    print(f"📂 位置: {os.getcwd()}")
    print("\n下一步:")
    print(f"  cd {PROJECT_NAME}")
    print("="*50)

if __name__ == '__main__':
    create_structure()