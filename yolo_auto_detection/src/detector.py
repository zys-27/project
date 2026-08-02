# YOLO检测模块
#!/usr/bin/env python3
from ultralytics import YOLO
import cv2
import numpy as np
from typing import List, Dict, Any, Optional

class YOLODetector:
    """YOLO目标检测器"""
    
    def __init__(self, 
                 model_path: str,
                 conf_threshold: float = 0.5,
                 iou_threshold: float = 0.45,
                 device: str = 'cpu'):
        """
        Args:
            model_path: 模型文件路径
            conf_threshold: 置信度阈值
            iou_threshold: NMS的IoU阈值
            device: 运行设备 'cpu' 或 'cuda'
        """
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold
        self.device = device
        
        # 加载模型
        print(f"[INFO] 加载模型: {model_path}")
        self.model = YOLO(model_path)
        
        # 获取类别名称
        self.class_names = self.model.names
        self.num_classes = len(self.class_names)
        print(f"[INFO] 模型已加载，支持 {self.num_classes} 个类别")
    
    def detect(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """
        对单张图像进行检测
        
        Args:
            image: OpenCV图像 (BGR格式)
            
        Returns:
            检测结果列表，每个结果包含：
            - bbox: [x1, y1, x2, y2]
            - confidence: 置信度
            - class_id: 类别ID
            - class_name: 类别名称
        """
        results = self.model(image, 
                           conf=self.conf_threshold,
                           iou=self.iou_threshold,
                           device=self.device)
        
        detections = []
        
        if results and len(results) > 0:
            boxes = results[0].boxes
            if boxes is not None:
                for box in boxes:
                    # 获取边界框坐标 (xyxy格式)
                    x1, y1, x2, y2 = box.xyxy[0].tolist()
                    x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                    
                    # 获取置信度和类别
                    confidence = float(box.conf[0].item())
                    class_id = int(box.cls[0].item())
                    class_name = self.class_names[class_id]
                    
                    detections.append({
                        'bbox': [x1, y1, x2, y2],
                        'confidence': confidence,
                        'class_id': class_id,
                        'class_name': class_name
                    })
        
        return detections
    
    def draw_detections(self, 
                        image: np.ndarray, 
                        detections: List[Dict[str, Any]]) -> np.ndarray:
        """
        在图像上绘制检测结果
        
        Args:
            image: 原始图像
            detections: 检测结果列表
            
        Returns:
            标注后的图像
        """
        # 创建副本避免修改原图
        annotated = image.copy()
        
        # 定义颜色
        colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), 
                  (255, 255, 0), (255, 0, 255), (0, 255, 255)]
        
        for i, det in enumerate(detections):
            x1, y1, x2, y2 = det['bbox']
            confidence = det['confidence']
            class_name = det['class_name']
            
            # 选择颜色
            color = colors[i % len(colors)]
            
            # 绘制边框
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
            
            # 绘制标签
            label = f"{class_name}: {confidence:.2f}"
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
            
            # 标签背景
            cv2.rectangle(annotated, 
                         (x1, y1 - label_size[1] - 10), 
                         (x1 + label_size[0], y1), 
                         color, -1)
            
            # 标签文字
            cv2.putText(annotated, label, 
                       (x1, y1 - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 
                       0.6, (255, 255, 255), 2)
        
        return annotated