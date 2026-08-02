# 主程序入口
#!/usr/bin/env python3
import cv2
import os
import yaml
from pathlib import Path
from datetime import datetime
from camera import CameraManager
from detector import YOLODetector
from utils import setup_logger, save_result

def load_config(config_path: str = "configs/config.yaml"):
    """加载配置文件"""
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    return config

def main():
    # 1. 加载配置
    config = load_config()
    logger = setup_logger()
    logger.info("程序启动")
    
    # 2. 初始化检测器
    detector = YOLODetector(
        model_path=config['model']['path'],
        conf_threshold=config['model']['confidence_threshold'],
        iou_threshold=config['model']['iou_threshold'],
        device=config['model']['device']
    )
    
    # 3. 初始化相机
    camera_source = config['input']['source']
    camera = CameraManager(source=camera_source)
    if not camera.open():
        logger.error("相机打开失败")
        return
    
    # 4. 准备输出目录
    output_dir = Path(config['output']['save_path'])
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 创建本次运行的时间戳子目录
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    session_dir = output_dir / timestamp
    session_dir.mkdir(exist_ok=True)
    
    logger.info(f"检测结果将保存到: {session_dir}")
    
    # 5. 主循环
    frame_count = 0
    show_result = config['output']['show_result']
    save_result_flag = config['output']['save_result']
    
    try:
        for frame in camera.get_frames():
            frame_count += 1
            
            # 执行检测
            detections = detector.detect(frame)
            
            # 绘制结果
            annotated_frame = detector.draw_detections(frame, detections)
            
            # 打印检测信息
            if detections:
                logger.info(f"帧 {frame_count}: 检测到 {len(detections)} 个目标")
                for det in detections:
                    logger.debug(f"  {det['class_name']}: {det['confidence']:.2f}")
            
            # 保存结果
            if save_result_flag:
                save_path = session_dir / f"frame_{frame_count:06d}.jpg"
                save_result(annotated_frame, str(save_path))
            
            # 显示结果
            if show_result:
                # 在图像上显示统计信息
                info_text = f"Frame: {frame_count} | Detections: {len(detections)}"
                cv2.putText(annotated_frame, info_text, 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                           0.8, (0, 255, 0), 2)
                
                cv2.imshow("YOLO Detection", annotated_frame)
                
                # 按 'q' 键退出
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    logger.info("用户手动停止")
                    break
    
    except KeyboardInterrupt:
        logger.info("程序被中断")
    finally:
        # 6. 清理资源
        camera.release()
        cv2.destroyAllWindows()
        logger.info("程序结束")

if __name__ == '__main__':
    main()