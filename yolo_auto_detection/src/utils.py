# 工具函数
#!/usr/bin/env python3
import cv2
import logging
import os
from pathlib import Path

def setup_logger(name: str = "yolo_detector", level=logging.INFO):
    """设置日志记录器"""
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # 控制台输出
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    
    # 文件输出
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    file_handler = logging.FileHandler(log_dir / "detection.log")
    file_handler.setLevel(level)
    
    # 格式化
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)
    
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    
    return logger

def save_result(image, save_path: str, quality: int = 95):
    """保存检测结果图像"""
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    cv2.imwrite(save_path, image, [cv2.IMWRITE_JPEG_QUALITY, quality])

def get_video_writer(output_path: str, width: int, height: int, fps: float):
    """创建视频写入器"""
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    return cv2.VideoWriter(output_path, fourcc, fps, (width, height))