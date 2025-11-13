#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
人体位置定位模块（基于声源定位）
通过麦克风阵列DOA角度估算人的位置
"""

import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped, Quaternion
from nav_msgs.msg import Odometry
from std_msgs.msg import UInt32, Bool
from app.action_node.tf_transformations import euler_from_quaternion, quaternion_from_euler


class PersonLocatorHandler:
    """人体位置定位处理器（集成到MainNode中）"""
    
    def __init__(self, node: Node):
        """
        Args:
            node: MainNode实例
        """
        self.node = node
        
        # 配置参数
        self.default_distance = 2.0  # 默认距离（米）
        self.frame_id = 'map'
        
        # 当前机器人位姿
        self.current_pose = None
        self.current_yaw = 0.0
        
        # 最新的声源角度
        self.latest_doa_angle = None
        
        self.node.get_logger().info('👤 人体位置定位处理器已初始化（声源定位模式）')
    
    def on_odom(self, msg: Odometry):
        """里程计回调，获取机器人当前位姿"""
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
        self.node.get_logger().debug(f'收到DOA角度: {self.latest_doa_angle}°')
    
    def on_summon_command(self, is_summon: bool) -> PoseStamped:
        """
        召唤命令回调
        
        Args:
            is_summon: True=召唤, False=取消
            
        Returns:
            PoseStamped: 人体位置，如果失败返回None
        """
        if not is_summon:
            return None
        
        self.node.get_logger().info('🎯 收到召唤命令，开始定位人体位置')
        
        if self.current_pose is None:
            self.node.get_logger().error('❌ 无法获取机器人当前位置')
            return None
        
        if self.latest_doa_angle is None:
            self.node.get_logger().warn('⚠️ 未收到声源角度，使用机器人正前方')
            doa_angle = 0.0
        else:
            doa_angle = self.latest_doa_angle
        
        # 计算人的位置
        person_pose = self.calculate_person_position(doa_angle)
        
        self.node.get_logger().info(
            f'📍 估算人体位置: x={person_pose.pose.position.x:.2f}, '
            f'y={person_pose.pose.position.y:.2f}, '
            f'基于DOA角度={doa_angle}°'
        )
        
        return person_pose
    
    def calculate_person_position(self, doa_angle: float) -> PoseStamped:
        """
        根据DOA角度和机器人当前位姿，计算人的位置
        
        Args:
            doa_angle: 声源方向角度（0-360°，0°为正前方）
            
        Returns:
            PoseStamped: 人的位置
        """
        # DOA角度转弧度（相对于机器人坐标系）
        # 假设DOA角度：0°=正前方，90°=右侧，180°=后方，270°=左侧
        doa_rad = math.radians(doa_angle)
        
        # 机器人在地图坐标系中的朝向
        robot_yaw = self.current_yaw
        
        # 人相对于地图坐标系的角度
        person_angle = robot_yaw + doa_rad
        
        # 人相对于机器人的距离（固定值）
        distance = self.default_distance
        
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
        
        # 朝向指向人（机器人到达后面向用户）
        quat = quaternion_from_euler(0, 0, person_angle)
        pose_msg.pose.orientation = Quaternion(
            x=quat[0],
            y=quat[1],
            z=quat[2],
            w=quat[3]
        )
        
        return pose_msg



