#!/usr/bin/env python3
"""
Wheeltec前进3米脚本 - 自动定位当前点并前进3米
使用方法: ros2 run wheeltec_nav2 forward_3m.py
"""

import rclpy
from geometry_msgs.msg import PoseStamped, PoseWithCovarianceStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
import time

def main():
    rclpy.init()
    navigator = BasicNavigator()

    try:
        print('等待Nav2系统激活...')
        navigator.waitUntilNav2Active()

        print('📍 设置当前位置为起点...')
        # 定位当前点为地图原点
        initial_pose = PoseWithCovarianceStamped()
        initial_pose.header.frame_id = 'map'
        initial_pose.header.stamp = navigator.get_clock().now().to_msg()
        initial_pose.pose.pose.position.x = 0.0
        initial_pose.pose.pose.position.y = 0.0
        initial_pose.pose.pose.position.z = 0.0
        initial_pose.pose.pose.orientation.x = 0.0
        initial_pose.pose.pose.orientation.y = 0.0
        initial_pose.pose.pose.orientation.z = 0.0
        initial_pose.pose.pose.orientation.w = 1.0
        navigator.setInitialPose(initial_pose)

        print('⏳ 等待定位完成...')
        time.sleep(3)

        print('🚀 开始前进3米...')
        # 相对于当前位置前进3米
        goal = PoseStamped()
        goal.header.frame_id = 'base_link'
        goal.header.stamp = navigator.get_clock().now().to_msg()
        goal.pose.position.x = 3.0  # 前进3米
        goal.pose.position.y = 0.0
        goal.pose.position.z = 0.0
        goal.pose.orientation.x = 0.0
        goal.pose.orientation.y = 0.0
        goal.pose.orientation.z = 0.0
        goal.pose.orientation.w = 1.0

        navigator.goToPose(goal)

        # 显示进度
        while not navigator.isTaskComplete():
            feedback = navigator.getFeedback()
            if feedback:
                remaining = feedback.distance_remaining
                elapsed = feedback.navigation_time.sec
                print(f'📏 剩余距离: {remaining:.1f}米, 已用时: {elapsed}秒')
            time.sleep(1)

        result = navigator.getResult()
        if result == TaskResult.SUCCEEDED:
            print('✅ 成功前进3米！')
        elif result == TaskResult.FAILED:
            print('❌ 前进失败（可能遇到障碍物）')
        elif result == TaskResult.CANCELED:
            print('⏹️ 任务被取消')
        else:
            print(f'⚠️ 导航结果: {result}')

    except Exception as e:
        print(f'错误: {e}')
    
    finally:
        navigator.lifecycleShutdown()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
