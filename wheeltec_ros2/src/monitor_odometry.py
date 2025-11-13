#!/usr/bin/env python3
"""
里程计监控节点
用于实时监控机器人的里程计数据，查看位置变化
"""
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
import math

class OdometryMonitor(Node):
    def __init__(self):
        super().__init__('odometry_monitor')
        
        # 订阅里程计话题
        self.odom_subscription = self.create_subscription(
            Odometry,
            '/odom_combined',  # 主要里程计话题
            self.odom_callback,
            10
        )
        
        # 也尝试订阅基础里程计话题
        self.odom_raw_subscription = self.create_subscription(
            Odometry,
            '/odom',  # 原始里程计话题
            self.odom_raw_callback,
            10
        )
        
        self.initial_pose = None
        self.previous_pose = None
        self.total_distance = 0.0
        self.pose_count = 0
        
        self.get_logger().info("里程计监控节点已启动")
        self.get_logger().info("正在监控话题: /odom_combined 和 /odom")
        self.get_logger().info("等待里程计数据...")

    def odom_callback(self, msg):
        """处理融合后的里程计数据"""
        self.process_odometry(msg, "融合里程计")

    def odom_raw_callback(self, msg):
        """处理原始里程计数据"""
        self.process_odometry(msg, "原始里程计")

    def process_odometry(self, msg, source_name):
        """处理里程计数据的通用函数"""
        current_pose = msg.pose.pose
        current_x = current_pose.position.x
        current_y = current_pose.position.y
        current_z = current_pose.position.z
        
        # 获取四元数并转换为欧拉角
        quat = current_pose.orientation
        yaw = self.get_yaw_from_quaternion(quat)
        
        self.pose_count += 1
        
        # 记录初始位置
        if self.initial_pose is None:
            self.initial_pose = current_pose
            self.get_logger().info(f"\n=== {source_name} 初始位置记录 ===")
            self.get_logger().info(f"初始 X: {current_x:.6f} m")
            self.get_logger().info(f"初始 Y: {current_y:.6f} m")
            self.get_logger().info(f"初始 Z: {current_z:.6f} m")
            self.get_logger().info(f"初始 Yaw: {math.degrees(yaw):.2f} 度")
            self.get_logger().info("=" * 40)
        
        # 计算相对于初始位置的变化
        delta_x = current_x - self.initial_pose.position.x
        delta_y = current_y - self.initial_pose.position.y
        delta_z = current_z - self.initial_pose.position.z
        
        # 计算总距离
        distance_from_start = math.sqrt(delta_x**2 + delta_y**2 + delta_z**2)
        
        # 计算增量距离（如果有前一个位置）
        incremental_distance = 0.0
        if self.previous_pose is not None:
            prev_x = self.previous_pose.position.x
            prev_y = self.previous_pose.position.y
            prev_z = self.previous_pose.position.z
            incremental_distance = math.sqrt(
                (current_x - prev_x)**2 + 
                (current_y - prev_y)**2 + 
                (current_z - prev_z)**2
            )
            self.total_distance += incremental_distance
        
        # 每10次更新打印一次详细信息
        if self.pose_count % 10 == 0:
            self.get_logger().info(f"\n--- {source_name} 位置更新 (第{self.pose_count}次) ---")
            self.get_logger().info(f"当前位置: X={current_x:.6f}, Y={current_y:.6f}, Z={current_z:.6f}")
            self.get_logger().info(f"相对变化: ΔX={delta_x:.6f}, ΔY={delta_y:.6f}, ΔZ={delta_z:.6f}")
            self.get_logger().info(f"距起点距离: {distance_from_start:.6f} m")
            self.get_logger().info(f"累计行程: {self.total_distance:.6f} m")
            self.get_logger().info(f"当前朝向: {math.degrees(yaw):.2f} 度")
        
        # 如果X方向移动超过2.5米，特别提醒
        if abs(delta_x) > 2.5:
            self.get_logger().warn(f"🎯 X方向已移动 {delta_x:.3f} m (目标3m)")
        
        # 更新前一个位置
        self.previous_pose = current_pose

    def get_yaw_from_quaternion(self, quaternion):
        """将四元数转换为yaw角"""
        x, y, z, w = quaternion.x, quaternion.y, quaternion.z, quaternion.w
        siny_cosp = 2 * (w * z + x * y)
        cosy_cosp = 1 - 2 * (y * y + z * z)
        return math.atan2(siny_cosp, cosy_cosp)

    def reset_measurement(self):
        """重置测量数据"""
        self.initial_pose = None
        self.previous_pose = None
        self.total_distance = 0.0
        self.pose_count = 0
        self.get_logger().info("🔄 测量数据已重置")

def main(args=None):
    rclpy.init(args=args)
    monitor = OdometryMonitor()
    
    try:
        monitor.get_logger().info("开始监控里程计数据...")
        monitor.get_logger().info("按 Ctrl+C 停止监控")
        rclpy.spin(monitor)
    except KeyboardInterrupt:
        monitor.get_logger().info("里程计监控已停止")
    finally:
        monitor.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
