# 相机模块
#!/usr/bin/env python3
import cv2
import os
from typing import Union, Generator

class CameraManager:
    """管理相机或视频文件输入"""
    
    def __init__(self, source: Union[int, str] = 0):
        """
        Args:
            source: 0表示默认摄像头，或视频/图片文件路径
        """
        self.source = source
        self.cap = None
        
    def open(self) -> bool:
        """打开视频源"""
        self.cap = cv2.VideoCapture(self.source)
        if not self.cap.isOpened():
            print(f"[ERROR] 无法打开视频源: {self.source}")
            return False
        
        # 获取视频信息
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"[INFO] 视频源已打开: {self.width}x{self.height}, {self.fps:.2f} FPS")
        return True
    
    def read_frame(self):
        """读取一帧图像"""
        if self.cap is None:
            raise RuntimeError("请先调用 open() 打开视频源")
        
        ret, frame = self.cap.read()
        if ret:
            return frame
        return None
    
    def get_frames(self) -> Generator:
        """生成器：逐帧获取图像"""
        while True:
            frame = self.read_frame()
            if frame is None:
                break
            yield frame
    
    def release(self):
        """释放资源"""
        if self.cap:
            self.cap.release()
            print("[INFO] 视频源已释放")