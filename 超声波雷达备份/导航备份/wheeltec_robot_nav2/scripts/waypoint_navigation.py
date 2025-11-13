#!/usr/bin/env python3
"""
Wheeltec多点导航脚本 - 自动多点导航后回到起点
使用方法: ros2 run wheeltec_robot_nav2 waypoint_navigation
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
import time

class WaypointNavigator(Node):
    def __init__(self):
        super().__init__('waypoint_navigator')
        self.get_logger().info('Wheeltec多点导航启动中...')
        
        # 初始化导航器
        self.navigator = BasicNavigator()
        
        # 等待Nav2激活
        self.get_logger().info('等待Nav2系统激活...')
        self.navigator.waitUntilNav2Active()
        self.get_logger().info('Nav2系统已激活!')
        
        # 预设路径点 (根据您的地图修改这些坐标)
        self.waypoints = [
            (2.0, 0.0, 0.0, 1.0),    # 点1: x, y, z, w
            (2.0, 2.0, 0.707, 0.707), # 点2: 
            (0.0, 2.0, 1.0, 0.0),    # 点3:
            (0.0, 0.0, 0.0, 1.0)     # 起点: 回到原点
        ]
        
        # 开始导航
        self.start_navigation()

    def create_pose(self, x, y, z_orient, w_orient):
        """创建姿态消息"""
        pose = PoseStamped()
        pose.header.frame_id = 'map'
        pose.header.stamp = self.navigator.get_clock().now().to_msg()
        pose.pose.position.x = x
        pose.pose.position.y = y
        pose.pose.position.z = 0.0
        pose.pose.orientation.x = 0.0
        pose.pose.orientation.y = 0.0
        pose.pose.orientation.z = z_orient
        pose.pose.orientation.w = w_orient
        return pose

    def start_navigation(self):
        """开始多点导航"""
        # 创建路径点列表
        goal_poses = []
        for i, (x, y, z, w) in enumerate(self.waypoints):
            pose = self.create_pose(x, y, z, w)
            goal_poses.append(pose)
            self.get_logger().info(f'路径点{i+1}: ({x:.1f}, {y:.1f})')
        
        self.get_logger().info(f'开始执行{len(goal_poses)}个路径点的导航任务...')
        
        # 循环导航
        cycle_count = 1
        while rclpy.ok():
            self.get_logger().info(f'========== 第{cycle_count}轮导航 ==========')
            
            # 执行路径点导航
            self.navigator.followWaypoints(goal_poses)
            
            i = 0
            while not self.navigator.isTaskComplete():
                i += 1
                feedback = self.navigator.getFeedback()
                if feedback and i % 10 == 0:  # 每10次循环打印一次状态
                    current_wp = feedback.current_waypoint + 1
                    total_wp = len(goal_poses)
                    self.get_logger().info(f'正在前往路径点: {current_wp}/{total_wp}')
                
                time.sleep(0.1)  # 避免CPU占用过高
            
            # 检查结果
            result = self.navigator.getResult()
            if result == TaskResult.SUCCEEDED:
                self.get_logger().info(f'第{cycle_count}轮导航完成！机器人已回到起点')
                self.get_logger().info('等待3秒后开始下一轮...')
                time.sleep(3)
                cycle_count += 1
            elif result == TaskResult.CANCELED:
                self.get_logger().warn('导航被取消')
                break
            elif result == TaskResult.FAILED:
                self.get_logger().error('导航失败，重试中...')
                time.sleep(2)
            else:
                self.get_logger().error('导航返回未知状态')
                break

    def destroy_node(self):
        """清理资源"""
        self.get_logger().info('停止导航...')
        self.navigator.lifecycleShutdown()
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    
    try:
        navigator = WaypointNavigator()
        rclpy.spin(navigator)
    except KeyboardInterrupt:
        print('\n用户停止导航')
    finally:
        if 'navigator' in locals():
            navigator.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
