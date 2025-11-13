#!/usr/bin/env python3
"""
简单的里程计检查工具
快速查看当前里程计位置
"""
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
import math
import sys

class SimpleOdomChecker(Node):
    def __init__(self):
        super().__init__('simple_odom_checker')
        
        # 订阅里程计话题
        self.odom_subscription = self.create_subscription(
            Odometry,
            '/odom_combined',
            self.odom_callback,
            10
        )
        
        self.received_data = False
        self.get_logger().info("正在获取里程计数据...")

    def odom_callback(self, msg):
        if not self.received_data:
            pose = msg.pose.pose
            x = pose.position.x
            y = pose.position.y
            z = pose.position.z
            
            # 转换四元数为角度
            quat = pose.orientation
            yaw = self.get_yaw_from_quaternion(quat)
            
            print(f"\n当前里程计位置:")
            print(f"X: {x:.6f} m")
            print(f"Y: {y:.6f} m") 
            print(f"Z: {z:.6f} m")
            print(f"Yaw: {math.degrees(yaw):.2f} 度")
            print(f"话题: /odom_combined")
            
            self.received_data = True
            rclpy.shutdown()

    def get_yaw_from_quaternion(self, quaternion):
        """将四元数转换为yaw角"""
        x, y, z, w = quaternion.x, quaternion.y, quaternion.z, quaternion.w
        siny_cosp = 2 * (w * z + x * y)
        cosy_cosp = 1 - 2 * (y * y + z * z)
        return math.atan2(siny_cosp, cosy_cosp)

def main(args=None):
    rclpy.init(args=args)
    checker = SimpleOdomChecker()
    
    try:
        # 最多等待5秒
        import time
        start_time = time.time()
        while rclpy.ok() and not checker.received_data and (time.time() - start_time) < 5.0:
            rclpy.spin_once(checker, timeout_sec=0.1)
        
        if not checker.received_data:
            print("错误: 5秒内未收到里程计数据")
            print("请检查:")
            print("1. 机器人是否已启动")
            print("2. 里程计话题 /odom_combined 是否在发布")
            print("运行 'ros2 topic list | grep odom' 查看可用话题")
            
    except KeyboardInterrupt:
        pass
    finally:
        checker.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()



























