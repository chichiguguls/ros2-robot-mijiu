#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基于视觉的人体检测模块
使用YOLO检测摄像头中的人体，并估算位置
"""

import numpy as np
import cv2
from typing import Optional, Tuple
import threading
import time


class VisionPersonDetector:
    """基于视觉的人体检测器"""
    
    def __init__(self, node, logger):
        """
        Args:
            node: ROS2 Node实例
            logger: 日志对象
        """
        self.node = node
        self.log = logger
        
        # 配置参数
        self.camera_fov = 60.0  # 摄像头视场角（度），将从相机内参更新
        self.min_confidence = 0.5  # 最小置信度
        
        # 相机内参
        self.camera_matrix = None
        self.image_width = None
        self.image_height = None
        
        # 最新的图像
        self.latest_image = None
        self.image_lock = threading.Lock()
        
        # YOLO模型
        self.model = None
        self.model_loaded = False
        
        # 尝试加载YOLO模型
        self._load_yolo_model()
        
        # 订阅摄像头话题
        self._setup_camera_subscription()
        
        self.log.info('📹 视觉人体检测器已初始化')
    
    def _load_yolo_model(self):
        """加载YOLO模型"""
        try:
            from ultralytics import YOLO
            self.model = YOLO('yolov8n.pt')  # 使用nano模型
            self.model_loaded = True
            self.log.info('✅ YOLO模型加载成功')
        except ImportError:
            self.log.warn('⚠️ ultralytics未安装，视觉检测不可用')
            self.log.warn('安装命令: pip3 install ultralytics')
            self.model_loaded = False
        except Exception as e:
            self.log.error(f'❌ YOLO模型加载失败: {e}')
            self.model_loaded = False
    
    def _setup_camera_subscription(self):
        """设置摄像头订阅 - 使用Orbbec相机"""
        try:
            from sensor_msgs.msg import Image, CameraInfo
            from cv_bridge import CvBridge
            
            self.bridge = CvBridge()
            
            # ===== 旧版Wheeltec相机订阅（已注释） =====
            # self.sub_image = self.node.create_subscription(
            #     Image,
            #     '/wheeltec/camera/image_raw',
            #     self._image_callback,
            #     10
            # )
            
            # ===== Orbbec相机订阅（当前使用） =====
            # 订阅Orbbec彩色图像话题
            self.sub_image = self.node.create_subscription(
                Image,
                '/color/image_raw',
                self._image_callback,
                10
            )
            
            # 订阅Orbbec相机内参话题
            self.camera_info_sub = self.node.create_subscription(
                CameraInfo,
                '/color/camera_info',
                self.camera_info_callback,
                10
            )
            
            self.log.info('✅ 已订阅Orbbec相机话题: /color/image_raw 和 /color/camera_info')
            self.log.info('   启动命令: ros2 run orbbec_camera orbbec_camera_node --ros-args -p enable_depth:=true -p enable_color:=true')
            
        except ImportError as e:
            self.log.warn(f'⚠️ cv_bridge未安装: {e}')
        except Exception as e:
            self.log.error(f'❌ 摄像头订阅失败: {e}')
    
    def camera_info_callback(self, msg):
        """相机内参回调"""
        try:
            # 保存相机内参
            self.camera_matrix = np.array(msg.k).reshape(3, 3)
            self.image_width = msg.width
            self.image_height = msg.height
            
            # 根据内参计算水平视场角
            if self.camera_matrix is not None:
                fx = self.camera_matrix[0, 0]  # 焦距
                self.camera_fov = 2 * np.arctan(self.image_width / (2 * fx)) * 180 / np.pi
                self.log.info(f'📷 相机内参已更新: FOV={self.camera_fov:.1f}°, 分辨率={self.image_width}x{self.image_height}')
                
        except Exception as e:
            self.log.error(f'❗ 相机内参处理失败: {e}')
    
    def _image_callback(self, msg):
        """摄像头图像回调"""
        try:
            # 转换图像
            cv_image = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
            
            with self.image_lock:
                self.latest_image = cv_image
                
        except Exception as e:
            self.log.debug(f'图像转换失败: {e}')
    
    def is_available(self) -> bool:
        """检查视觉检测是否可用"""
        return self.model_loaded and self.latest_image is not None
    
    def detect_person(self, target_angle: Optional[float] = None) -> Optional[Tuple[float, float]]:
        """
        检测人体并返回相对位置
        
        Args:
            target_angle: 目标角度（用于筛选），None表示不筛选
            
        Returns:
            Tuple[angle, distance]: (角度, 距离), 如果未检测到返回None
        """
        if not self.is_available():
            self.log.warn('⚠️ 视觉检测不可用')
            return None
        
        with self.image_lock:
            if self.latest_image is None:
                return None
            image = self.latest_image.copy()
        
        try:
            # 运行YOLO检测（只检测人）
            results = self.model(image, classes=[0], verbose=False)
            
            if len(results) == 0 or len(results[0].boxes) == 0:
                self.log.debug('未检测到人体')
                return None
            
            # 获取所有检测到的人
            boxes = results[0].boxes
            
            # 选择最佳目标
            best_box = self._select_best_person(boxes, image.shape, target_angle)
            
            if best_box is None:
                return None
            
            # 计算角度和距离
            angle, distance = self._calculate_position(best_box, image.shape)
            
            self.log.info(f'📹 视觉检测: 角度={angle:.1f}°, 距离={distance:.2f}m')
            
            return angle, distance
            
        except Exception as e:
            self.log.error(f'❌ 人体检测失败: {e}')
            return None
    
    def _select_best_person(self, boxes, image_shape, target_angle):
        """
        选择最佳人体目标
        
        优先级：
        1. 如果有目标角度，选择最接近的
        2. 否则选择最大的（最近的）
        """
        if len(boxes) == 0:
            return None
        
        img_height, img_width = image_shape[:2]
        img_center_x = img_width / 2
        
        best_box = None
        best_score = -float('inf')
        
        for box in boxes:
            # 置信度过滤
            if box.conf[0] < self.min_confidence:
                continue
            
            x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
            
            # 计算边界框中心
            center_x = (x1 + x2) / 2
            box_width = x2 - x1
            box_height = y2 - y1
            box_area = box_width * box_height
            
            # 计算角度（相对于图像中心）
            center_offset = center_x - img_center_x
            
            if self.camera_matrix is not None:
                # 使用相机内参精确计算角度
                fx = self.camera_matrix[0, 0]  # 水平焦距
                angle = np.arctan(center_offset / fx) * 180 / np.pi
            else:
                # 使用FOV估算角度
                angle_per_pixel = self.camera_fov / img_width
                angle = center_offset * angle_per_pixel
            
            if target_angle is not None:
                # 有目标角度：选择最接近目标角度的
                angle_diff = abs(angle - target_angle)
                score = -angle_diff + box_area * 0.001  # 角度优先，尺寸次要
            else:
                # 无目标角度：选择最大的（最近的）
                score = box_area
            
            if score > best_score:
                best_score = score
                best_box = box
        
        return best_box
    
    def _calculate_position(self, box, image_shape) -> Tuple[float, float]:
        """
        计算人体相对位置
        
        Returns:
            Tuple[angle, distance]: (角度°, 距离m)
        """
        img_height, img_width = image_shape[:2]
        
        # 获取边界框
        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
        
        # 计算中心点
        center_x = (x1 + x2) / 2
        center_y = (y1 + y2) / 2
        
        # 计算角度（相对于图像中心）
        img_center_x = img_width / 2
        center_offset = center_x - img_center_x
        
        if self.camera_matrix is not None:
            # 使用相机内参精确计算角度
            fx = self.camera_matrix[0, 0]  # 水平焦距
            angle = np.arctan(center_offset / fx) * 180 / np.pi
        else:
            # 使用FOV估算角度
            angle_per_pixel = self.camera_fov / img_width
            angle = center_offset * angle_per_pixel
        
        # 估算距离（基于边界框高度）
        box_height = y2 - y1
        distance = self._estimate_distance_from_height(box_height, img_height)
        
        return angle, distance
    
    def _estimate_distance_from_height(self, box_height: float, img_height: float) -> float:
        """
        根据边界框高度估算距离
        
        如果有相机内参，使用更精确的计算方法
        否则使用简单的比例模型
        """
        if self.camera_matrix is not None and self.image_height is not None:
            # 使用相机内参进行精确计算
            # 假设平均人高 1.7米
            real_person_height = 1.7  # 米
            
            # 相机焦距（像素）
            fy = self.camera_matrix[1, 1]
            
            # 距离 = (真实高度 * 焦距) / 像素高度
            distance = (real_person_height * fy) / box_height
            
            # 限制在合理范围
            distance = max(0.5, min(distance, 8.0))
            
        else:
            # 使用简单的反比例模型（兼容旧版本）
            height_ratio = box_height / img_height
            
            # distance = k / height_ratio
            # 当 height_ratio = 1.0 时，distance = 0.5
            # 当 height_ratio = 0.25 时，distance = 2.0
            k = 0.5  # 校准系数
            
            distance = k / max(height_ratio, 0.1)  # 避免除零
            
            # 限制在合理范围
            distance = max(0.5, min(distance, 5.0))
        
        return distance
    
    def get_latest_detection_image(self):
        """获取最新的检测结果图像（用于调试）"""
        with self.image_lock:
            if self.latest_image is None:
                return None
            return self.latest_image.copy()



