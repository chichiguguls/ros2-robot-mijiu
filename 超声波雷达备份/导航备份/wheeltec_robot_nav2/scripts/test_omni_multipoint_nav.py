#!/usr/bin/env python3
"""
全向轮机器人多点导航测试脚本
专门用于测试全向轮机器人的多点导航功能
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped, Twist
from nav_msgs.msg import Path
from action_msgs.msg import GoalStatus
from nav2_msgs.action import NavigateThroughPoses
from rclpy.action import ActionClient
import time
import math

class OmniMultipointNavTest(Node):
    def __init__(self):
        super().__init__('omni_multipoint_nav_test')
        
        # Action client for multi-point navigation
        self.nav_client = ActionClient(self, NavigateThroughPoses, 'navigate_through_poses')
        
        # 订阅器监控状态
        self.cmd_vel_sub = self.create_subscription(
            Twist, '/cmd_vel', self.cmd_vel_callback, 10)
        
        self.path_sub = self.create_subscription(
            Path, '/plan', self.path_callback, 10)
        
        # 状态变量
        self.navigation_active = False
        self.path_received = False
        self.cmd_vel_received = False
        self.goal_sent = False
        self.completed_points = 0
        self.total_points = 0
        
        # 全向轮运动监控
        self.x_movement_detected = False
        self.y_movement_detected = False
        self.rotation_detected = False
        
        self.get_logger().info('🤖 全向轮机器人多点导航测试节点已启动')
        
        # 等待action服务器
        self.get_logger().info('⏳ 等待多点导航服务器...')
        if not self.nav_client.wait_for_server(timeout_sec=15.0):
            self.get_logger().error('❌ 多点导航服务器未响应')
            return
        
        self.get_logger().info('✅ 多点导航服务器已连接')
        
        # 启动测试
        self.test_timer = self.create_timer(3.0, self.run_test)
    
    def cmd_vel_callback(self, msg):
        """速度指令回调 - 监控全向轮运动"""
        if not self.cmd_vel_received:
            self.get_logger().info('✅ 收到速度指令')
            self.cmd_vel_received = True
        
        # 检查各种运动类型
        if abs(msg.linear.x) > 0.02:
            if not self.x_movement_detected:
                self.get_logger().info('🔄 检测到X轴运动 (前后)')
                self.x_movement_detected = True
            self.navigation_active = True
        
        if abs(msg.linear.y) > 0.02:  # 全向轮特有的横向运动
            if not self.y_movement_detected:
                self.get_logger().info('↔️ 检测到Y轴运动 (横向) - 全向轮特色!')
                self.y_movement_detected = True
            self.navigation_active = True
        
        if abs(msg.angular.z) > 0.02:
            if not self.rotation_detected:
                self.get_logger().info('🌀 检测到旋转运动')
                self.rotation_detected = True
            self.navigation_active = True
        
        # 检查异常的速度指令
        if abs(msg.linear.x) > 0.6 or abs(msg.linear.y) > 0.6 or abs(msg.angular.z) > 2.5:
            self.get_logger().warn(
                f'⚠️ 异常速度指令: vx={msg.linear.x:.3f}, vy={msg.linear.y:.3f}, wz={msg.angular.z:.3f}')
    
    def path_callback(self, msg):
        """路径回调"""
        if not self.path_received:
            self.get_logger().info(f'✅ 收到规划路径: {len(msg.poses)} 个点')
            self.path_received = True
    
    def run_test(self):
        """运行测试"""
        if not self.goal_sent:
            self.send_multipoint_goal()
            self.goal_sent = True
        else:
            self.check_status()
    
    def send_multipoint_goal(self):
        """发送多点测试目标 - 专为全向轮设计"""
        goal_msg = NavigateThroughPoses.Goal()
        
        # 设计全向轮测试路径：展示各种运动能力
        test_poses = []
        
        # 点1: 前进 (测试X轴运动)
        pose1 = PoseStamped()
        pose1.header.frame_id = 'map'
        pose1.header.stamp = self.get_clock().now().to_msg()
        pose1.pose.position.x = 1.0
        pose1.pose.position.y = 0.0
        pose1.pose.position.z = 0.0
        pose1.pose.orientation.w = 1.0
        test_poses.append(pose1)
        
        # 点2: 横向移动 (测试Y轴运动 - 全向轮特色)
        pose2 = PoseStamped()
        pose2.header.frame_id = 'map'
        pose2.header.stamp = self.get_clock().now().to_msg()
        pose2.pose.position.x = 1.0
        pose2.pose.position.y = 1.0
        pose2.pose.position.z = 0.0
        pose2.pose.orientation.w = 1.0
        test_poses.append(pose2)
        
        # 点3: 对角移动 (测试组合运动)
        pose3 = PoseStamped()
        pose3.header.frame_id = 'map'
        pose3.header.stamp = self.get_clock().now().to_msg()
        pose3.pose.position.x = 0.0
        pose3.pose.position.y = 1.0
        pose3.pose.position.z = 0.0
        # 添加旋转 (测试角度变化)
        pose3.pose.orientation.z = math.sin(math.pi/4)  # 90度旋转
        pose3.pose.orientation.w = math.cos(math.pi/4)
        test_poses.append(pose3)
        
        # 点4: 回到原点 (测试复杂路径)
        pose4 = PoseStamped()
        pose4.header.frame_id = 'map'
        pose4.header.stamp = self.get_clock().now().to_msg()
        pose4.pose.position.x = 0.0
        pose4.pose.position.y = 0.0
        pose4.pose.position.z = 0.0
        pose4.pose.orientation.w = 1.0
        test_poses.append(pose4)
        
        goal_msg.poses = test_poses
        self.total_points = len(test_poses)
        
        self.get_logger().info('🎯 发送全向轮多点测试目标:')
        self.get_logger().info('   点1: (1.0, 0.0) - 前进运动')
        self.get_logger().info('   点2: (1.0, 1.0) - 横向运动')
        self.get_logger().info('   点3: (0.0, 1.0) - 对角+旋转')
        self.get_logger().info('   点4: (0.0, 0.0) - 回到原点')
        
        # 发送目标
        future = self.nav_client.send_goal_async(
            goal_msg, 
            feedback_callback=self.feedback_callback
        )
        future.add_done_callback(self.goal_response_callback)
    
    def goal_response_callback(self, future):
        """目标响应回调"""
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().error('❌ 多点导航目标被拒绝')
            return
        
        self.get_logger().info('✅ 多点导航目标已接受')
        
        # 等待结果
        result_future = goal_handle.get_result_async()
        result_future.add_done_callback(self.result_callback)
    
    def feedback_callback(self, feedback_msg):
        """反馈回调"""
        feedback = feedback_msg.feedback
        current_waypoint = feedback.current_waypoint
        
        if current_waypoint > self.completed_points:
            self.completed_points = current_waypoint
            self.get_logger().info(f'📍 已完成路径点: {self.completed_points}/{self.total_points}')
    
    def result_callback(self, future):
        """结果回调"""
        result = future.result().result
        status = future.result().status
        
        if status == GoalStatus.STATUS_SUCCEEDED:
            self.get_logger().info('🎉 多点导航成功完成！')
        elif status == GoalStatus.STATUS_CANCELED:
            self.get_logger().warn('⚠️ 多点导航被取消')
        elif status == GoalStatus.STATUS_ABORTED:
            self.get_logger().error('❌ 多点导航中止')
        else:
            self.get_logger().warn(f'⚠️ 多点导航结束，状态: {status}')
        
        # 生成全向轮测试报告
        self.generate_omni_report()
    
    def check_status(self):
        """检查状态"""
        # 检查各个组件是否正常
        issues = []
        
        if not self.path_received:
            issues.append('未收到路径规划')
        
        if not self.cmd_vel_received:
            issues.append('未收到速度指令')
        
        if not self.navigation_active:
            issues.append('机器人未开始运动')
        
        if issues:
            self.get_logger().warn('⚠️ 检测到问题:')
            for issue in issues:
                self.get_logger().warn(f'   • {issue}')
            
            self.provide_omni_fixes(issues)
    
    def provide_omni_fixes(self, issues):
        """提供全向轮专用修复建议"""
        self.get_logger().info('💡 全向轮机器人修复建议:')
        
        if '未收到路径规划' in issues:
            self.get_logger().info('   • 检查planner_server是否支持全向轮运动模型')
            self.get_logger().info('   • 确认motion_model_for_search设置正确')
            self.get_logger().info('   • 检查目标点是否在地图内且可达')
        
        if '未收到速度指令' in issues:
            self.get_logger().info('   • 检查MPPI控制器是否配置为Omni模式')
            self.get_logger().info('   • 降低控制器频率 (建议8-12Hz)')
            self.get_logger().info('   • 减少batch_size参数')
        
        if '机器人未开始运动' in issues:
            self.get_logger().info('   • 检查全向轮驱动器是否正常')
            self.get_logger().info('   • 确认3自由度运动都可用 (x, y, θ)')
            self.get_logger().info('   • 检查机器人足迹参数设置')
    
    def generate_omni_report(self):
        """生成全向轮测试报告"""
        self.get_logger().info('=' * 60)
        self.get_logger().info('📊 全向轮机器人多点导航测试报告')
        self.get_logger().info('=' * 60)
        
        # 检查各项功能
        tests = [
            ('路径规划', self.path_received),
            ('速度控制', self.cmd_vel_received),
            ('机器人运动', self.navigation_active),
            ('X轴运动 (前后)', self.x_movement_detected),
            ('Y轴运动 (横向)', self.y_movement_detected),  # 全向轮特有
            ('旋转运动', self.rotation_detected),
            ('多点完成', self.completed_points >= self.total_points)
        ]
        
        passed = 0
        for test_name, result in tests:
            status = '✅ 通过' if result else '❌ 失败'
            self.get_logger().info(f'{test_name}: {status}')
            if result:
                passed += 1
        
        success_rate = (passed / len(tests)) * 100
        self.get_logger().info(f'总体成功率: {success_rate:.1f}%')
        
        # 全向轮特殊评估
        omni_features = [
            ('横向运动能力', self.y_movement_detected),
            ('多自由度组合', self.x_movement_detected and self.y_movement_detected),
            ('复杂路径导航', self.completed_points >= 3)
        ]
        
        self.get_logger().info('')
        self.get_logger().info('🤖 全向轮特色功能评估:')
        omni_passed = 0
        for feature_name, result in omni_features:
            status = '✅ 优秀' if result else '❌ 需改进'
            self.get_logger().info(f'{feature_name}: {status}')
            if result:
                omni_passed += 1
        
        omni_rate = (omni_passed / len(omni_features)) * 100
        self.get_logger().info(f'全向轮特色功能: {omni_rate:.1f}%')
        
        # 综合评价
        if success_rate >= 90 and omni_rate >= 80:
            self.get_logger().info('🎉 优秀！全向轮机器人导航系统运行完美')
        elif success_rate >= 70:
            self.get_logger().info('👍 良好，全向轮导航基本正常，建议优化参数')
        else:
            self.get_logger().warn('⚠️ 需要改进，建议使用全向轮优化参数')
        
        self.get_logger().info('=' * 60)
        
        # 提供优化建议
        if success_rate < 90:
            self.get_logger().info('💡 全向轮优化建议:')
            self.get_logger().info('   • 使用专门的全向轮参数配置')
            self.get_logger().info('   • 降低MPPI控制器计算复杂度')
            self.get_logger().info('   • 增加路径点间等待时间')
            self.get_logger().info('   • 优化代价地图更新频率')

def main(args=None):
    rclpy.init(args=args)
    
    node = OmniMultipointNavTest()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('🛑 全向轮测试被用户中断')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()





