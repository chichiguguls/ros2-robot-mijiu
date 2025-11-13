#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
混合人体定位模块
结合声源定位（DOA）和视觉检测，提供最佳定位精度
"""

import math
from typing import Optional, Tuple
from geometry_msgs.msg import PoseStamped, Quaternion
from nav_msgs.msg import Odometry
from std_msgs.msg import UInt32
from app.action_node.tf_transformations import euler_from_quaternion, quaternion_from_euler
from app.action_node.vision_person_detector import VisionPersonDetector


class HybridPersonLocator:
    """混合人体定位处理器"""
    
    def __init__(self, node):
        """
        Args:
            node: MainNode实例
        """
        self.node = node
        self.log = node.get_logger()
        
        # 配置参数
        self.default_distance = 2.0  # DOA默认距离（米）
        self.frame_id = 'map'
        
        # 定位策略
        self.strategy = 'hybrid'  # 'doa', 'vision', 'hybrid'
        
        # 当前机器人位姿
        self.current_pose = None
        self.current_yaw = 0.0
        
        # 声源定位
        self.latest_doa_angle = None
        self.doa_confidence = 0.0
        
        # 视觉检测器
        self.vision_detector = VisionPersonDetector(node, self.log)
        
        self.log.info('🔀 混合人体定位器已初始化')
        self.log.info(f'   定位策略: {self.strategy}')
        self.log.info(f'   DOA默认距离: {self.default_distance}m')
    
    def on_odom(self, msg: Odometry):
        """里程计回调"""
        self.current_pose = msg.pose.pose
        
        # 提取yaw角度
        orientation = msg.pose.pose.orientation
        _, _, self.current_yaw = euler_from_quaternion([
            orientation.x,
            orientation.y,
            orientation.z,
            orientation.w
        ])
    
    def on_awake_angle(self, msg: UInt32):
        """DOA角度回调"""
        self.latest_doa_angle = msg.data
        self.doa_confidence = 0.8  # 假设DOA有80%的置信度
        self.log.debug(f'收到DOA角度: {self.latest_doa_angle}°')
    
    def locate_person(self) -> Optional[PoseStamped]:
        """
        定位人体位置（混合策略）
        
        策略：
        1. 优先使用DOA快速确定大致方向
        2. 如果视觉可用，使用视觉精确定位
        3. 结合两者结果，返回最优估计
        
        Returns:
            PoseStamped: 人体位置，失败返回None
        """
        if self.current_pose is None:
            self.log.error('❌ 无法获取机器人当前位置')
            return None
        
        self.log.info('🔀 开始混合定位...')
        
        # 阶段1：声源定位（快速粗定位）
        doa_angle, doa_distance = self._locate_by_doa()
        
        # 阶段2：视觉检测（精确定位）
        vision_angle, vision_distance = self._locate_by_vision(doa_angle)
        
        # 阶段3：融合结果
        final_angle, final_distance = self._fuse_results(
            doa_angle, doa_distance,
            vision_angle, vision_distance
        )
        
        if final_angle is None:
            self.log.error('❌ 所有定位方法均失败')
            return None
        
        # 计算最终位置
        person_pose = self._calculate_pose(final_angle, final_distance)
        
        self.log.info(
            f'✅ 混合定位完成: 角度={final_angle:.1f}°, 距离={final_distance:.2f}m'
        )
        
        return person_pose
    
    def _locate_by_doa(self) -> Tuple[Optional[float], Optional[float]]:
        """
        基于DOA的定位
        
        Returns:
            Tuple[angle, distance]: (角度°, 距离m), 失败返回(None, None)
        """
        if self.latest_doa_angle is None:
            self.log.warn('⚠️ 未收到DOA角度')
            return None, None
        
        angle = self.latest_doa_angle
        distance = self.default_distance
        
        self.log.info(f'🎤 声源定位: 角度={angle:.1f}°, 距离={distance:.2f}m(估算)')
        
        return angle, distance
    
    def _locate_by_vision(self, hint_angle: Optional[float] = None) -> Tuple[Optional[float], Optional[float]]:
        """
        基于视觉的定位
        
        Args:
            hint_angle: 提示角度（来自DOA），用于筛选目标
            
        Returns:
            Tuple[angle, distance]: (角度°, 距离m), 失败返回(None, None)
        """
        if not self.vision_detector.is_available():
            self.log.debug('⚠️ 视觉检测不可用')
            return None, None
        
        try:
            # 检测人体
            result = self.vision_detector.detect_person(target_angle=hint_angle)
            
            if result is None:
                self.log.warn('⚠️ 视觉未检测到人体')
                return None, None
            
            angle, distance = result
            
            self.log.info(f'📹 视觉定位: 角度={angle:.1f}°, 距离={distance:.2f}m')
            
            return angle, distance
            
        except Exception as e:
            self.log.error(f'❌ 视觉定位失败: {e}')
            return None, None
    
    def _fuse_results(self, 
                     doa_angle: Optional[float], doa_distance: Optional[float],
                     vision_angle: Optional[float], vision_distance: Optional[float]
                     ) -> Tuple[Optional[float], Optional[float]]:
        """
        融合DOA和视觉结果
        
        策略：
        - 如果只有一个可用，使用该结果
        - 如果都可用，视觉优先（更准确）
        - 如果视觉角度与DOA差异过大，可能是误检，使用DOA
        
        Returns:
            Tuple[angle, distance]: 融合后的结果
        """
        # 情况1：只有DOA可用
        if vision_angle is None and doa_angle is not None:
            self.log.info('🎤 使用声源定位结果')
            return doa_angle, doa_distance
        
        # 情况2：只有视觉可用
        if doa_angle is None and vision_angle is not None:
            self.log.info('📹 使用视觉定位结果')
            return vision_angle, vision_distance
        
        # 情况3：都不可用
        if doa_angle is None and vision_angle is None:
            return None, None
        
        # 情况4：都可用，进行融合
        self.log.info('🔀 融合DOA和视觉结果...')
        
        # 计算角度差异
        angle_diff = abs(vision_angle - doa_angle)
        if angle_diff > 180:
            angle_diff = 360 - angle_diff
        
        # 如果角度差异很大（>30°），可能是误检
        if angle_diff > 30:
            self.log.warn(f'⚠️ DOA和视觉角度差异过大({angle_diff:.1f}°)，使用DOA')
            return doa_angle, doa_distance
        
        # 否则使用视觉结果（更精确）
        self.log.info(f'✅ 使用视觉结果（角度差异{angle_diff:.1f}°可接受）')
        return vision_angle, vision_distance
    
    def _calculate_pose(self, angle: float, distance: float) -> PoseStamped:
        """
        根据角度和距离计算位姿
        
        Args:
            angle: 相对于机器人的角度（度）
            distance: 距离（米）
            
        Returns:
            PoseStamped: 人体位置
        """
        # 角度转弧度
        angle_rad = math.radians(angle)
        
        # 机器人在地图坐标系中的朝向
        robot_yaw = self.current_yaw
        
        # 人相对于地图坐标系的角度
        person_angle = robot_yaw + angle_rad
        
        # 转换为笛卡尔坐标（地图坐标系）
        person_x = self.current_pose.position.x + distance * math.cos(person_angle)
        person_y = self.current_pose.position.y + distance * math.sin(person_angle)
        
        # 构建PoseStamped消息
        pose_msg = PoseStamped()
        pose_msg.header.stamp = self.node.get_clock().now().to_msg()
        pose_msg.header.frame_id = self.frame_id
        
        pose_msg.pose.position.x = person_x
        pose_msg.pose.position.y = person_y
        pose_msg.pose.position.z = 0.0
        
        # 朝向指向人
        quat = quaternion_from_euler(0, 0, person_angle)
        pose_msg.pose.orientation = Quaternion(
            x=quat[0],
            y=quat[1],
            z=quat[2],
            w=quat[3]
        )
        
        return pose_msg
    
    def set_strategy(self, strategy: str):
        """
        设置定位策略
        
        Args:
            strategy: 'doa', 'vision', 'hybrid'
        """
        if strategy in ['doa', 'vision', 'hybrid']:
            self.strategy = strategy
            self.log.info(f'定位策略已切换为: {strategy}')
        else:
            self.log.warn(f'⚠️ 未知策略: {strategy}')



