#!/usr/bin/env python3
"""
导航系统诊断脚本
用于诊断和解决导航过程中的常见问题
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, PoseStamped
from nav_msgs.msg import OccupancyGrid, Path
from sensor_msgs.msg import LaserScan
from std_msgs.msg import String
import time
import psutil
import threading

class NavDiagnostics(Node):
    def __init__(self):
        super().__init__('nav_diagnostics')
        
        # 诊断数据
        self.cmd_vel_count = 0
        self.path_received = False
        self.goal_received = False
        self.costmap_updates = 0
        self.scan_data_count = 0
        
        # 性能监控
        self.start_time = time.time()
        self.last_cmd_vel_time = 0
        self.cmd_vel_frequency = 0
        
        # 订阅器
        self.cmd_vel_sub = self.create_subscription(
            Twist, '/cmd_vel', self.cmd_vel_callback, 10)
        
        self.goal_sub = self.create_subscription(
            PoseStamped, '/goal_pose', self.goal_callback, 10)
        
        self.path_sub = self.create_subscription(
            Path, '/plan', self.path_callback, 10)
        
        self.costmap_sub = self.create_subscription(
            OccupancyGrid, '/local_costmap/costmap', self.costmap_callback, 10)
        
        self.scan_sub = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, 10)
        
        # 诊断定时器
        self.diagnostic_timer = self.create_timer(5.0, self.run_diagnostics)
        
        self.get_logger().info('🔍 导航诊断系统已启动')
        
    def cmd_vel_callback(self, msg):
        """速度指令回调"""
        self.cmd_vel_count += 1
        current_time = time.time()
        
        if self.last_cmd_vel_time > 0:
            time_diff = current_time - self.last_cmd_vel_time
            if time_diff > 0:
                self.cmd_vel_frequency = 1.0 / time_diff
        
        self.last_cmd_vel_time = current_time
        
        # 检查是否有异常的速度指令
        if abs(msg.linear.x) > 1.0 or abs(msg.angular.z) > 3.0:
            self.get_logger().warn(
                f'⚠️ 异常速度指令: v={msg.linear.x:.3f}, w={msg.angular.z:.3f}')
    
    def goal_callback(self, msg):
        """目标回调"""
        self.goal_received = True
        self.get_logger().info(
            f'🎯 新目标: x={msg.pose.position.x:.2f}, y={msg.pose.position.y:.2f}')
    
    def path_callback(self, msg):
        """路径回调"""
        self.path_received = True
        path_length = len(msg.poses)
        if path_length > 0:
            self.get_logger().info(f'📍 路径规划成功: {path_length} 个路径点')
        else:
            self.get_logger().warn('⚠️ 收到空路径')
    
    def costmap_callback(self, msg):
        """代价地图回调"""
        self.costmap_updates += 1
        
        # 分析代价地图
        if len(msg.data) > 0:
            obstacle_cells = sum(1 for cell in msg.data if cell > 50)
            unknown_cells = sum(1 for cell in msg.data if cell == -1)
            total_cells = len(msg.data)
            
            obstacle_ratio = obstacle_cells / total_cells
            unknown_ratio = unknown_cells / total_cells
            
            if obstacle_ratio > 0.5:
                self.get_logger().warn(
                    f'⚠️ 代价地图障碍物过多: {obstacle_ratio*100:.1f}%')
            
            if unknown_ratio > 0.3:
                self.get_logger().warn(
                    f'⚠️ 代价地图未知区域过多: {unknown_ratio*100:.1f}%')
    
    def scan_callback(self, msg):
        """激光扫描回调"""
        self.scan_data_count += 1
        
        # 检查激光数据质量
        valid_ranges = [r for r in msg.ranges if msg.range_min <= r <= msg.range_max]
        if len(valid_ranges) < len(msg.ranges) * 0.7:
            self.get_logger().warn(
                f'⚠️ 激光数据质量差: 有效数据比例 {len(valid_ranges)/len(msg.ranges)*100:.1f}%')
    
    def run_diagnostics(self):
        """运行诊断"""
        elapsed_time = time.time() - self.start_time
        
        self.get_logger().info('=' * 60)
        self.get_logger().info(f'🔍 导航系统诊断报告 (运行时间: {elapsed_time:.1f}秒)')
        self.get_logger().info('=' * 60)
        
        # 系统资源检查
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        
        self.get_logger().info(f'💻 系统资源:')
        self.get_logger().info(f'   CPU使用率: {cpu_percent:.1f}%')
        self.get_logger().info(f'   内存使用率: {memory.percent:.1f}%')
        
        if cpu_percent > 80:
            self.get_logger().warn('⚠️ CPU使用率过高，可能影响控制器性能')
        
        if memory.percent > 85:
            self.get_logger().warn('⚠️ 内存使用率过高，可能影响系统性能')
        
        # 数据流检查
        self.get_logger().info(f'📊 数据流状态:')
        self.get_logger().info(f'   速度指令数: {self.cmd_vel_count}')
        self.get_logger().info(f'   速度指令频率: {self.cmd_vel_frequency:.1f}Hz')
        self.get_logger().info(f'   代价地图更新: {self.costmap_updates}')
        self.get_logger().info(f'   激光扫描数: {self.scan_data_count}')
        
        # 问题诊断
        issues_found = []
        
        # 检查控制器频率
        if self.cmd_vel_frequency > 0 and self.cmd_vel_frequency < 15:
            issues_found.append('控制器频率偏低')
            
        # 检查数据流
        expected_cmd_vel_rate = 20  # Hz
        actual_cmd_vel_rate = self.cmd_vel_count / elapsed_time if elapsed_time > 0 else 0
        
        if actual_cmd_vel_rate < expected_cmd_vel_rate * 0.5:
            issues_found.append('速度指令频率异常')
        
        if self.costmap_updates < elapsed_time * 2:  # 期望至少2Hz
            issues_found.append('代价地图更新频率偏低')
        
        if not self.path_received and elapsed_time > 10:
            issues_found.append('未收到路径规划结果')
        
        # 报告问题和建议
        if issues_found:
            self.get_logger().warn('⚠️ 发现问题:')
            for issue in issues_found:
                self.get_logger().warn(f'   • {issue}')
            
            self.get_logger().info('💡 建议解决方案:')
            self.provide_solutions(issues_found)
        else:
            self.get_logger().info('✅ 系统运行正常')
        
        self.get_logger().info('=' * 60)
    
    def provide_solutions(self, issues):
        """提供解决方案"""
        solutions = {
            '控制器频率偏低': [
                '降低controller_frequency参数 (从20Hz到10Hz)',
                '减少MPPI控制器的batch_size参数',
                '减少time_steps参数',
                '关闭轨迹可视化 (visualize: false)'
            ],
            '速度指令频率异常': [
                '检查控制器服务器是否正常运行',
                '检查路径规划是否成功',
                '检查目标点是否可达',
                '重启导航系统'
            ],
            '代价地图更新频率偏低': [
                '降低代价地图update_frequency参数',
                '减小代价地图尺寸 (width/height)',
                '检查激光雷达数据是否正常',
                '优化代价地图插件配置'
            ],
            '未收到路径规划结果': [
                '检查目标点是否在地图范围内',
                '检查起始点定位是否准确',
                '增加路径规划容忍度 (tolerance)',
                '检查代价地图是否有可行路径'
            ]
        }
        
        for issue in issues:
            if issue in solutions:
                self.get_logger().info(f'   {issue}:')
                for solution in solutions[issue]:
                    self.get_logger().info(f'     - {solution}')

def main(args=None):
    rclpy.init(args=args)
    
    node = NavDiagnostics()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('🛑 诊断被用户中断')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()





