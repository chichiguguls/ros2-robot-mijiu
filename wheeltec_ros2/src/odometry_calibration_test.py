#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
里程计校准测试脚本
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import time
import math

class OdometryCalibrationTest(Node):
    def __init__(self):
        super().__init__('odometry_calibration_test')
        
        # 发布器和订阅器
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.odom_sub = self.create_subscription(Odometry, '/odom_combined', self.odom_callback, 10)
        
        # 里程计数据
        self.start_x = None
        self.start_y = None
        self.start_yaw = None
        self.current_x = 0.0
        self.current_y = 0.0
        self.current_yaw = 0.0
        
        self.get_logger().info('里程计校准测试节点已启动')
    
    def odom_callback(self, msg):
        """里程计回调"""
        self.current_x = msg.pose.pose.position.x
        self.current_y = msg.pose.pose.position.y
        
        # 转换四元数到欧拉角
        orientation_q = msg.pose.pose.orientation
        siny_cosp = 2 * (orientation_q.w * orientation_q.z + orientation_q.x * orientation_q.y)
        cosy_cosp = 1 - 2 * (orientation_q.y * orientation_q.y + orientation_q.z * orientation_q.z)
        self.current_yaw = math.atan2(siny_cosp, cosy_cosp)
    
    def reset_odometry(self):
        """重置里程计起点"""
        self.start_x = self.current_x
        self.start_y = self.current_y
        self.start_yaw = self.current_yaw
        self.get_logger().info(f'里程计起点已重置: x={self.start_x:.3f}, y={self.start_y:.3f}, yaw={self.start_yaw:.3f}')
    
    def get_distance_traveled(self):
        """计算行驶距离"""
        if self.start_x is None:
            return 0.0
        dx = self.current_x - self.start_x
        dy = self.current_y - self.start_y
        return math.sqrt(dx*dx + dy*dy)
    
    def get_angle_traveled(self):
        """计算旋转角度"""
        if self.start_yaw is None:
            return 0.0
        angle_diff = self.current_yaw - self.start_yaw
        # 处理角度环绕
        while angle_diff > math.pi:
            angle_diff -= 2 * math.pi
        while angle_diff < -math.pi:
            angle_diff += 2 * math.pi
        return angle_diff
    
    def move_forward(self, distance, speed=0.1):
        """前进指定距离"""
        self.get_logger().info(f'开始前进 {distance}m，速度 {speed}m/s')
        self.reset_odometry()
        
        twist = Twist()
        twist.linear.x = speed
        
        # 计算需要的时间
        duration = distance / speed
        start_time = time.time()
        
        while (time.time() - start_time) < duration:
            self.cmd_pub.publish(twist)
            time.sleep(0.1)
        
        # 停止
        twist.linear.x = 0.0
        self.cmd_pub.publish(twist)
        
        # 等待稳定
        time.sleep(1.0)
        
        actual_distance = self.get_distance_traveled()
        error = actual_distance - distance
        error_percent = (error / distance) * 100
        
        self.get_logger().info(f'目标距离: {distance}m')
        self.get_logger().info(f'里程计距离: {actual_distance:.3f}m')
        self.get_logger().info(f'误差: {error:.3f}m ({error_percent:.1f}%)')
        
        return actual_distance, error
    
    def rotate_angle(self, angle, speed=0.3):
        """旋转指定角度（弧度）"""
        self.get_logger().info(f'开始旋转 {math.degrees(angle):.1f}度，速度 {speed}rad/s')
        self.reset_odometry()
        
        twist = Twist()
        twist.angular.z = speed if angle > 0 else -speed
        
        # 计算需要的时间
        duration = abs(angle) / speed
        start_time = time.time()
        
        while (time.time() - start_time) < duration:
            self.cmd_pub.publish(twist)
            time.sleep(0.1)
        
        # 停止
        twist.angular.z = 0.0
        self.cmd_pub.publish(twist)
        
        # 等待稳定
        time.sleep(1.0)
        
        actual_angle = self.get_angle_traveled()
        error = actual_angle - angle
        error_percent = (error / angle) * 100
        
        self.get_logger().info(f'目标角度: {math.degrees(angle):.1f}度')
        self.get_logger().info(f'里程计角度: {math.degrees(actual_angle):.1f}度')
        self.get_logger().info(f'误差: {math.degrees(error):.1f}度 ({error_percent:.1f}%)')
        
        return actual_angle, error

def main():
    rclpy.init()
    
    node = OdometryCalibrationTest()
    
    print("\n=== 里程计校准测试 ===")
    print("请确保机器人在空旷区域，按Enter开始测试...")
    input()
    
    # 等待里程计数据
    print("等待里程计数据...")
    while node.start_x is None:
        rclpy.spin_once(node, timeout_sec=0.1)
    
    try:
        # 直线测试
        print("\n--- 直线测试 ---")
        print("请在机器人前方放置2米标记，按Enter开始")
        input()
        
        distance, error = node.move_forward(2.0, 0.1)
        linear_calibration = 2.0 / distance if distance > 0 else 1.0
        
        print(f"\n直线校准系数: {linear_calibration:.4f}")
        print("请测量机器人实际移动距离并记录")
        
        # 旋转测试
        print("\n--- 旋转测试 ---")
        print("机器人将原地旋转360度，请观察最终朝向，按Enter开始")
        input()
        
        angle, error = node.rotate_angle(2 * math.pi, 0.3)
        angular_calibration = (2 * math.pi) / angle if angle > 0 else 1.0
        
        print(f"\n旋转校准系数: {angular_calibration:.4f}")
        
        # 显示建议的参数调整
        print("\n=== 校准建议 ===")
        print(f"wheel_radius 调整系数: {linear_calibration:.4f}")
        print(f"wheel_separation 调整系数: {angular_calibration:.4f}")
        
        print("\n请根据以上系数调整参数文件中的 wheel_radius 和 wheel_separation")
        
    except KeyboardInterrupt:
        print("\n测试被中断")
    finally:
        # 停止机器人
        twist = Twist()
        node.cmd_pub.publish(twist)
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()



























