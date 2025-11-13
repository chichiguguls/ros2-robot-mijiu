#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
让小车精确移动3米的脚本
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import time

class Move3Meters(Node):
    def __init__(self):
        super().__init__('move_3m')
        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        
    def move_forward(self, distance=3.0, speed=0.1):
        """
        让小车前进指定距离
        distance: 距离（米）
        speed: 速度（米/秒）
        """
        # 计算需要的时间
        duration = distance / speed
        
        self.get_logger().info(f'开始前进 {distance}米，速度 {speed}m/s，预计用时 {duration:.1f}秒')
        
        # 创建Twist消息
        twist = Twist()
        twist.linear.x = speed
        twist.linear.y = 0.0
        twist.linear.z = 0.0
        twist.angular.x = 0.0
        twist.angular.y = 0.0
        twist.angular.z = 0.0
        
        # 记录开始时间
        start_time = time.time()
        
        # 持续发布速度命令
        while (time.time() - start_time) < duration:
            self.publisher.publish(twist)
            time.sleep(0.02)  # 50Hz发布频率，更稳定
        
        # 停止机器人
        twist.linear.x = 0.0
        self.publisher.publish(twist)
        
        self.get_logger().info('移动完成，机器人已停止')

def main():
    rclpy.init()
    
    node = Move3Meters()
    
    try:
        print("准备让小车前进3米...")
        print("按Enter开始，或输入自定义距离（米）:")
        user_input = input().strip()
        
        if user_input:
            try:
                distance = float(user_input)
            except ValueError:
                distance = 3.0
                print("输入无效，使用默认距离3米")
        else:
            distance = 3.0
        
        node.move_forward(distance, 0.1)
        
    except KeyboardInterrupt:
        print("\n程序被中断")
    finally:
        # 确保机器人停止
        twist = Twist()
        node.publisher.publish(twist)
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
