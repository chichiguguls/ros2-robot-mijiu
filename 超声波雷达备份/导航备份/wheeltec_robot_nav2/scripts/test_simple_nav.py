#!/usr/bin/env python3
"""
简单导航测试脚本
用于测试基本的单点导航功能
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped, Twist
from nav_msgs.msg import Path
from action_msgs.msg import GoalStatus
from nav2_msgs.action import NavigateToPose
from rclpy.action import ActionClient
import time

class SimpleNavTest(Node):
    def __init__(self):
        super().__init__('simple_nav_test')
        
        # Action client for navigation
        self.nav_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        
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
        
        self.get_logger().info('🧪 简单导航测试节点已启动')
        
        # 等待action服务器
        self.get_logger().info('⏳ 等待导航服务器...')
        if not self.nav_client.wait_for_server(timeout_sec=10.0):
            self.get_logger().error('❌ 导航服务器未响应')
            return
        
        self.get_logger().info('✅ 导航服务器已连接')
        
        # 启动测试
        self.test_timer = self.create_timer(3.0, self.run_test)
    
    def cmd_vel_callback(self, msg):
        """速度指令回调"""
        if not self.cmd_vel_received:
            self.get_logger().info('✅ 收到速度指令')
            self.cmd_vel_received = True
        
        # 检查是否有运动
        if abs(msg.linear.x) > 0.01 or abs(msg.angular.z) > 0.01:
            if not self.navigation_active:
                self.get_logger().info('🚀 机器人开始运动')
                self.navigation_active = True
    
    def path_callback(self, msg):
        """路径回调"""
        if not self.path_received:
            self.get_logger().info(f'✅ 收到规划路径: {len(msg.poses)} 个点')
            self.path_received = True
    
    def run_test(self):
        """运行测试"""
        if not self.goal_sent:
            self.send_test_goal()
            self.goal_sent = True
        else:
            self.check_status()
    
    def send_test_goal(self):
        """发送测试目标"""
        goal_msg = NavigateToPose.Goal()
        
        # 设置一个简单的测试目标 (前方1米)
        goal_msg.pose.header.frame_id = 'map'
        goal_msg.pose.header.stamp = self.get_clock().now().to_msg()
        goal_msg.pose.pose.position.x = 1.0
        goal_msg.pose.pose.position.y = 0.0
        goal_msg.pose.pose.position.z = 0.0
        goal_msg.pose.pose.orientation.x = 0.0
        goal_msg.pose.pose.orientation.y = 0.0
        goal_msg.pose.pose.orientation.z = 0.0
        goal_msg.pose.pose.orientation.w = 1.0
        
        self.get_logger().info('🎯 发送测试目标: (1.0, 0.0)')
        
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
            self.get_logger().error('❌ 目标被拒绝')
            return
        
        self.get_logger().info('✅ 目标已接受')
        
        # 等待结果
        result_future = goal_handle.get_result_async()
        result_future.add_done_callback(self.result_callback)
    
    def feedback_callback(self, feedback_msg):
        """反馈回调"""
        feedback = feedback_msg.feedback
        distance_remaining = feedback.distance_remaining
        
        self.get_logger().info(f'📍 剩余距离: {distance_remaining:.2f}m')
    
    def result_callback(self, future):
        """结果回调"""
        result = future.result().result
        status = future.result().status
        
        if status == GoalStatus.STATUS_SUCCEEDED:
            self.get_logger().info('🎉 导航成功完成！')
        elif status == GoalStatus.STATUS_CANCELED:
            self.get_logger().warn('⚠️ 导航被取消')
        elif status == GoalStatus.STATUS_ABORTED:
            self.get_logger().error('❌ 导航中止')
        else:
            self.get_logger().warn(f'⚠️ 导航结束，状态: {status}')
        
        # 生成测试报告
        self.generate_report()
    
    def check_status(self):
        """检查状态"""
        elapsed_time = time.time()
        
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
            
            self.provide_quick_fixes(issues)
    
    def provide_quick_fixes(self, issues):
        """提供快速修复建议"""
        self.get_logger().info('💡 快速修复建议:')
        
        if '未收到路径规划' in issues:
            self.get_logger().info('   • 检查planner_server是否运行')
            self.get_logger().info('   • 检查目标点是否在地图内')
            self.get_logger().info('   • 检查机器人定位是否准确')
        
        if '未收到速度指令' in issues:
            self.get_logger().info('   • 检查controller_server是否运行')
            self.get_logger().info('   • 检查控制器频率设置')
        
        if '机器人未开始运动' in issues:
            self.get_logger().info('   • 检查机器人驱动是否正常')
            self.get_logger().info('   • 检查cmd_vel话题映射')
            self.get_logger().info('   • 检查安全系统是否阻止运动')
    
    def generate_report(self):
        """生成测试报告"""
        self.get_logger().info('=' * 50)
        self.get_logger().info('📊 简单导航测试报告')
        self.get_logger().info('=' * 50)
        
        # 检查各项功能
        tests = [
            ('路径规划', self.path_received),
            ('速度控制', self.cmd_vel_received),
            ('机器人运动', self.navigation_active)
        ]
        
        passed = 0
        for test_name, result in tests:
            status = '✅ 通过' if result else '❌ 失败'
            self.get_logger().info(f'{test_name}: {status}')
            if result:
                passed += 1
        
        success_rate = (passed / len(tests)) * 100
        self.get_logger().info(f'总体成功率: {success_rate:.1f}%')
        
        if success_rate >= 100:
            self.get_logger().info('🎉 所有测试通过！导航系统运行正常')
        elif success_rate >= 66:
            self.get_logger().info('👍 大部分测试通过，建议检查失败项')
        else:
            self.get_logger().warn('⚠️ 多项测试失败，需要检查系统配置')
        
        self.get_logger().info('=' * 50)

def main(args=None):
    rclpy.init(args=args)
    
    node = SimpleNavTest()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('🛑 测试被用户中断')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()





