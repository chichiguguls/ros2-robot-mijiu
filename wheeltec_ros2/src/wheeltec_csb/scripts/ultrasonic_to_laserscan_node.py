#!/usr/bin/env python3
"""
超声波到LaserScan转换节点
功能：将3个DYP-A21超声波传感器的Range数据转换为虚拟LaserScan，供Nav2使用
作者：Wheeltec CSB Team
日期：2025-10-18
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, Range
from geometry_msgs.msg import PointStamped, TransformStamped
from tf2_ros import TransformListener, Buffer, TransformException
import math
import numpy as np


class UltrasonicToLaserScan(Node):
    """将超声波Range数据转换为虚拟LaserScan的节点"""
    
    def __init__(self):
        super().__init__('ultrasonic_to_laserscan')
        
        # ==================== 参数配置 ====================
        self.declare_parameter('scan_frame', 'base_link')
        self.declare_parameter('publish_rate', 10.0)
        self.declare_parameter('scan_angle_min', -3.14159)  # -180°
        self.declare_parameter('scan_angle_max', 3.14159)   # +180°
        self.declare_parameter('scan_angle_increment', 0.0174533)  # 1° (π/180)
        self.declare_parameter('range_min', 0.02)  # 超声波最小有效距离（米）
        self.declare_parameter('range_max', 2.0)   # 超声波最大有效距离（米，仅用近距离）
        
        # 防止自身识别：通过footprint多边形判断，而非简单距离过滤
        # 这样即使机器人紧邻墙壁/桌子启动，也能正确检测到真实障碍物
        
        # 超声波传感器配置（基于实际位置）
        self.declare_parameter('front_x', 0.0)
        self.declare_parameter('front_y', 0.15)
        self.declare_parameter('front_z', 0.31)
        self.declare_parameter('middle_x', 0.0)
        self.declare_parameter('middle_y', 0.13)
        self.declare_parameter('middle_z', 0.91)
        self.declare_parameter('back_x', 0.0)
        self.declare_parameter('back_y', -0.10)
        self.declare_parameter('back_z', 0.50)
        
        # 读取参数
        self.scan_frame = self.get_parameter('scan_frame').value
        self.publish_rate = self.get_parameter('publish_rate').value
        self.angle_min = self.get_parameter('scan_angle_min').value
        self.angle_max = self.get_parameter('scan_angle_max').value
        self.angle_increment = self.get_parameter('scan_angle_increment').value
        self.range_min = self.get_parameter('range_min').value
        self.range_max = self.get_parameter('range_max').value
        
        # 传感器位置（x, y, z）
        self.sensor_positions = {
            'front': (
                self.get_parameter('front_x').value,
                self.get_parameter('front_y').value,
                self.get_parameter('front_z').value
            ),
            'middle': (
                self.get_parameter('middle_x').value,
                self.get_parameter('middle_y').value,
                self.get_parameter('middle_z').value
            ),
            'back': (
                self.get_parameter('back_x').value,
                self.get_parameter('back_y').value,
                self.get_parameter('back_z').value
            )
        }
        
        # 传感器方向（弧度）
        self.sensor_angles = {
            'front': 0.0,        # 0° 正前方
            'middle': 0.0,       # 0° 正前方（稍微偏上）
            'back': 3.14159      # 180° 正后方
        }
        
        # 超声波视场角（30°，单侧15°）
        self.fov_angle = 0.523599  # 30° in radians
        
        # ==================== 数据存储 ====================
        self.ranges = {
            'front': self.range_max,
            'middle': self.range_max,
            'back': self.range_max
        }
        
        self.last_update_time = {
            'front': self.get_clock().now(),
            'middle': self.get_clock().now(),
            'back': self.get_clock().now()
        }
        
        self.timeout = 0.5  # 数据超时时间（秒）
        
        # ==================== 订阅超声波话题 ====================
        self.sub_front = self.create_subscription(
            Range, '/ultrasonic/front', self.front_callback, 10)
        self.sub_middle = self.create_subscription(
            Range, '/ultrasonic/middle', self.middle_callback, 10)
        self.sub_back = self.create_subscription(
            Range, '/ultrasonic/back', self.back_callback, 10)
        
        # ==================== 发布虚拟LaserScan ====================
        self.scan_pub = self.create_publisher(LaserScan, '/ultrasonic_scan', 10)
        
        # ==================== 定时发布 ====================
        self.timer = self.create_timer(1.0 / self.publish_rate, self.publish_scan)
        
        self.get_logger().info('🚀 超声波到LaserScan转换节点已启动')
        self.get_logger().info(f'   发布话题: /ultrasonic_scan @ {self.publish_rate} Hz')
        self.get_logger().info(f'   坐标系: {self.scan_frame}')
        self.get_logger().info(f'   有效范围: {self.range_min}m - {self.range_max}m')
        self.get_logger().info(f'   自身过滤: 基于robot_footprint多边形判断')
    
    def front_callback(self, msg: Range):
        """前方超声波回调"""
        if self.is_valid_range(msg.range):
            self.ranges['front'] = msg.range
            self.last_update_time['front'] = self.get_clock().now()
    
    def middle_callback(self, msg: Range):
        """中部超声波回调"""
        if self.is_valid_range(msg.range):
            self.ranges['middle'] = msg.range
            self.last_update_time['middle'] = self.get_clock().now()
    
    def back_callback(self, msg: Range):
        """后方超声波回调"""
        if self.is_valid_range(msg.range):
            self.ranges['back'] = msg.range
            self.last_update_time['back'] = self.get_clock().now()
    
    def is_valid_range(self, range_value: float) -> bool:
        """检查距离是否有效"""
        return (self.range_min <= range_value <= self.range_max)
    
    def is_data_fresh(self, sensor_name: str) -> bool:
        """检查传感器数据是否新鲜"""
        elapsed = (self.get_clock().now() - self.last_update_time[sensor_name]).nanoseconds / 1e9
        return elapsed < self.timeout
    
    def filter_self_detection(self, sensor_name: str, range_value: float) -> float:
        """过滤机器人自身的误检测
        
        优化方法（基于用户建议）：
        1. 将测距值从传感器坐标系转换到 base_link
        2. 判断点是否落在**收缩后的** robot_footprint 内
        3. 收缩距离取决于传感器安装位置，避免误过滤紧邻障碍物
        
        为什么要收缩footprint？
        - 传感器可能安装在机器人边缘（如本例y=0.15m，接近footprint边界0.19m）
        - 如果不收缩，紧邻墙壁启动时，墙壁会被误判为自身
        - 收缩后，只有真正在机器人"核心区域"的点才会被过滤
        """
        # 获取传感器位置和朝向
        x, y, z = self.sensor_positions[sensor_name]
        angle = self.sensor_angles[sensor_name]
        
        # 计算障碍物点在base_link坐标系中的位置
        obstacle_x = x + range_value * math.cos(angle)
        obstacle_y = y + range_value * math.sin(angle)
        
        # 定义机器人footprint（根据param_senior_diff.yaml）
        # 原始footprint: [[-0.07, -0.19], [-0.07, 0.19], [0.35, 0.19], [0.35, -0.19]]
        # 
        # 收缩策略：向内收缩8cm，形成"核心区域"
        # 只有检测点在核心区域内，才认为是自身
        # 这样即使机器人紧邻墙壁（5cm），墙壁也不会被误判
        shrink_margin = 0.08  # 收缩8cm
        
        robot_footprint_shrunk = [
            (-0.07 + shrink_margin, -0.19 + shrink_margin),  # 左后
            (-0.07 + shrink_margin, 0.19 - shrink_margin),   # 左前
            (0.35 - shrink_margin, 0.19 - shrink_margin),    # 右前
            (0.35 - shrink_margin, -0.19 + shrink_margin)    # 右后
        ]
        
        # 判断障碍物点是否在收缩后的footprint内
        if self.point_in_polygon(obstacle_x, obstacle_y, robot_footprint_shrunk):
            # 在核心区域内，认为是自身或传感器互相检测，过滤掉
            return self.range_max
        
        # 在核心区域外，是真实障碍物（即使距离很近）
        return range_value
    
    def point_in_polygon(self, x: float, y: float, polygon: list) -> bool:
        """射线法判断点是否在多边形内
        
        Args:
            x, y: 待判断点的坐标
            polygon: 多边形顶点列表 [(x1,y1), (x2,y2), ...]
        
        Returns:
            True: 点在多边形内
            False: 点在多边形外
        """
        n = len(polygon)
        inside = False
        
        p1x, p1y = polygon[0]
        for i in range(1, n + 1):
            p2x, p2y = polygon[i % n]
            if y > min(p1y, p2y):
                if y <= max(p1y, p2y):
                    if x <= max(p1x, p2x):
                        if p1y != p2y:
                            xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                        if p1x == p2x or x <= xinters:
                            inside = not inside
            p1x, p1y = p2x, p2y
        
        return inside
    
    def publish_scan(self):
        """发布虚拟LaserScan"""
        scan = LaserScan()
        
        # 设置header
        scan.header.stamp = self.get_clock().now().to_msg()
        scan.header.frame_id = self.scan_frame
        
        # 设置扫描参数
        scan.angle_min = self.angle_min
        scan.angle_max = self.angle_max
        scan.angle_increment = self.angle_increment
        scan.time_increment = 0.0
        scan.scan_time = 1.0 / self.publish_rate
        scan.range_min = self.range_min
        scan.range_max = self.range_max
        
        # 计算扫描点数
        num_readings = int((self.angle_max - self.angle_min) / self.angle_increment) + 1
        
        # 初始化所有点为最大距离（无障碍）
        ranges = [self.range_max] * num_readings
        
        # ==================== 填充超声波数据 ====================
        current_time = self.get_clock().now()
        
        for sensor_name, sensor_angle in self.sensor_angles.items():
            # 检查数据是否新鲜
            if not self.is_data_fresh(sensor_name):
                continue
            
            # 获取传感器距离
            sensor_range = self.ranges[sensor_name]
            
            # 过滤自身检测
            sensor_range = self.filter_self_detection(sensor_name, sensor_range)
            
            # 如果超出有效范围，跳过
            if sensor_range >= self.range_max:
                continue
            
            # 计算传感器覆盖的角度范围（±15°）
            angle_start = sensor_angle - self.fov_angle / 2.0
            angle_end = sensor_angle + self.fov_angle / 2.0
            
            # 将传感器数据填充到对应的角度范围
            for i in range(num_readings):
                angle = self.angle_min + i * self.angle_increment
                
                # 处理角度环绕（-π到π）
                angle_diff = self.normalize_angle(angle - sensor_angle)
                
                if abs(angle_diff) <= self.fov_angle / 2.0:
                    # 在视场角范围内，使用最小距离（保守策略）
                    ranges[i] = min(ranges[i], sensor_range)
        
        # ==================== 智能滤波 ====================
        # 中值滤波，去除孤立的噪声点
        ranges = self.median_filter(ranges, window_size=5)
        
        scan.ranges = ranges
        
        # 发布
        self.scan_pub.publish(scan)
        
        # 调试信息（每5秒打印一次）
        if int(current_time.nanoseconds / 1e9) % 5 == 0:
            self.get_logger().info(
                f'📡 虚拟扫描: 前={self.ranges["front"]:.2f}m, '
                f'中={self.ranges["middle"]:.2f}m, '
                f'后={self.ranges["back"]:.2f}m',
                throttle_duration_sec=5.0
            )
    
    def normalize_angle(self, angle: float) -> float:
        """将角度归一化到[-π, π]"""
        while angle > math.pi:
            angle -= 2.0 * math.pi
        while angle < -math.pi:
            angle += 2.0 * math.pi
        return angle
    
    def median_filter(self, data: list, window_size: int = 5) -> list:
        """中值滤波，去除孤立噪声点"""
        if window_size < 3 or window_size % 2 == 0:
            return data  # 窗口大小必须是奇数且>=3
        
        filtered = data.copy()
        half_window = window_size // 2
        
        for i in range(half_window, len(data) - half_window):
            window = data[i - half_window : i + half_window + 1]
            filtered[i] = sorted(window)[half_window]  # 中值
        
        return filtered


def main(args=None):
    rclpy.init(args=args)
    node = UltrasonicToLaserScan()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

