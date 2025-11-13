#!/usr/bin/env python3
"""
地图偏移问题分析工具
帮助诊断SLAM建图中的偏移和扭曲问题
"""
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
import math
import time
import numpy as np

class MapDriftAnalyzer(Node):
    def __init__(self):
        super().__init__('map_drift_analyzer')
        
        # 订阅话题
        self.odom_sub = self.create_subscription(
            Odometry, '/odom_combined', self.odom_callback, 10)
        self.scan_sub = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, 10)
        
        # 数据存储
        self.odom_data = []
        self.scan_data = []
        self.start_time = time.time()
        
        # 分析参数
        self.last_odom = None
        self.total_distance = 0.0
        self.total_rotation = 0.0
        self.scan_quality_scores = []
        
        self.get_logger().info("🔍 地图偏移问题分析器已启动")
        self.get_logger().info("正在收集数据进行分析...")
        
    def odom_callback(self, msg):
        current_time = time.time() - self.start_time
        
        # 计算里程计质量
        if self.last_odom is not None:
            # 计算移动距离
            dx = msg.pose.pose.position.x - self.last_odom.pose.pose.position.x
            dy = msg.pose.pose.position.y - self.last_odom.pose.pose.position.y
            distance = math.sqrt(dx*dx + dy*dy)
            self.total_distance += distance
            
            # 计算旋转角度
            current_yaw = self.get_yaw(msg.pose.pose.orientation)
            last_yaw = self.get_yaw(self.last_odom.pose.pose.orientation)
            delta_yaw = abs(current_yaw - last_yaw)
            if delta_yaw > math.pi:
                delta_yaw = 2*math.pi - delta_yaw
            self.total_rotation += delta_yaw
        
        self.last_odom = msg
        
        # 存储数据用于分析
        self.odom_data.append({
            'time': current_time,
            'x': msg.pose.pose.position.x,
            'y': msg.pose.pose.position.y,
            'yaw': self.get_yaw(msg.pose.pose.orientation),
            'linear_vel': math.sqrt(
                msg.twist.twist.linear.x**2 + 
                msg.twist.twist.linear.y**2
            ),
            'angular_vel': abs(msg.twist.twist.angular.z)
        })
    
    def scan_callback(self, msg):
        current_time = time.time() - self.start_time
        
        # 分析激光扫描质量
        ranges = np.array(msg.ranges)
        valid_ranges = ranges[(ranges >= msg.range_min) & (ranges <= msg.range_max)]
        
        if len(valid_ranges) > 0:
            quality_score = self.calculate_scan_quality(valid_ranges, msg)
            self.scan_quality_scores.append(quality_score)
            
            self.scan_data.append({
                'time': current_time,
                'valid_points': len(valid_ranges),
                'total_points': len(ranges),
                'mean_range': np.mean(valid_ranges),
                'std_range': np.std(valid_ranges),
                'quality_score': quality_score
            })
    
    def get_yaw(self, quaternion):
        """四元数转欧拉角"""
        x, y, z, w = quaternion.x, quaternion.y, quaternion.z, quaternion.w
        siny_cosp = 2 * (w * z + x * y)
        cosy_cosp = 1 - 2 * (y * y + z * z)
        return math.atan2(siny_cosp, cosy_cosp)
    
    def calculate_scan_quality(self, ranges, scan_msg):
        """计算激光扫描质量分数"""
        # 基础分数
        score = 100.0
        
        # 有效点比例
        valid_ratio = len(ranges) / len(scan_msg.ranges)
        if valid_ratio < 0.8:
            score -= (0.8 - valid_ratio) * 50
        
        # 测距变化程度（特征丰富度）
        range_variation = np.std(ranges) / np.mean(ranges) if np.mean(ranges) > 0 else 0
        if range_variation < 0.2:  # 环境特征太少
            score -= (0.2 - range_variation) * 100
        
        # 检查是否有太多相同距离（可能是走廊）
        unique_ranges = len(np.unique(np.round(ranges, 1)))
        if unique_ranges < len(ranges) * 0.3:
            score -= 20
        
        return max(0, score)
    
    def analyze_drift_causes(self):
        """分析偏移原因"""
        if len(self.odom_data) < 10 or len(self.scan_data) < 10:
            self.get_logger().warn("数据不足，请运行更长时间")
            return
        
        print("\n" + "="*70)
        print("🔍 地图偏移问题诊断报告")
        print("="*70)
        
        # 1. 里程计分析
        self.analyze_odometry_drift()
        
        # 2. 激光扫描分析
        self.analyze_scan_quality()
        
        # 3. 运动模式分析
        self.analyze_motion_pattern()
        
        # 4. 提供解决建议
        self.provide_solutions()
    
    def analyze_odometry_drift(self):
        """分析里程计偏移"""
        print(f"\n📊 1. 里程计质量分析")
        print("-" * 40)
        
        if len(self.odom_data) < 2:
            print("里程计数据不足")
            return
        
        # 计算里程计漂移
        start_pos = self.odom_data[0]
        end_pos = self.odom_data[-1]
        
        displacement = math.sqrt(
            (end_pos['x'] - start_pos['x'])**2 + 
            (end_pos['y'] - start_pos['y'])**2
        )
        
        # 计算速度变化
        velocities = [data['linear_vel'] for data in self.odom_data]
        angular_vels = [data['angular_vel'] for data in self.odom_data]
        
        print(f"总移动距离: {self.total_distance:.2f} m")
        print(f"总旋转角度: {math.degrees(self.total_rotation):.1f}°")
        print(f"净位移: {displacement:.2f} m")
        print(f"平均线速度: {np.mean(velocities):.3f} m/s")
        print(f"平均角速度: {math.degrees(np.mean(angular_vels)):.1f}°/s")
        
        # 里程计质量评估
        if self.total_distance > 0:
            drift_ratio = abs(displacement - self.total_distance) / self.total_distance
            if drift_ratio > 0.1:
                print(f"⚠️ 里程计漂移严重: {drift_ratio*100:.1f}%")
            elif drift_ratio > 0.05:
                print(f"⚠️ 里程计有轻微漂移: {drift_ratio*100:.1f}%")
            else:
                print(f"✅ 里程计质量良好: {drift_ratio*100:.1f}%")
    
    def analyze_scan_quality(self):
        """分析激光扫描质量"""
        print(f"\n📡 2. 激光扫描质量分析")
        print("-" * 40)
        
        if not self.scan_quality_scores:
            print("激光扫描数据不足")
            return
        
        avg_quality = np.mean(self.scan_quality_scores)
        min_quality = np.min(self.scan_quality_scores)
        
        avg_valid_points = np.mean([data['valid_points'] for data in self.scan_data])
        avg_total_points = np.mean([data['total_points'] for data in self.scan_data])
        
        print(f"平均扫描质量: {avg_quality:.1f}/100")
        print(f"最低扫描质量: {min_quality:.1f}/100")
        print(f"平均有效点数: {avg_valid_points:.0f}/{avg_total_points:.0f}")
        
        # 质量评估
        if avg_quality < 50:
            print("❌ 激光扫描质量差 - 主要偏移原因")
        elif avg_quality < 70:
            print("⚠️ 激光扫描质量一般 - 可能导致偏移")
        else:
            print("✅ 激光扫描质量良好")
        
        # 检查环境特征
        avg_std = np.mean([data['std_range'] for data in self.scan_data])
        if avg_std < 0.5:
            print("⚠️ 环境特征不丰富，建议在有更多障碍物的区域建图")
    
    def analyze_motion_pattern(self):
        """分析运动模式"""
        print(f"\n🚗 3. 运动模式分析")
        print("-" * 40)
        
        if len(self.odom_data) < 10:
            print("运动数据不足")
            return
        
        # 分析运动类型
        total_linear = sum(data['linear_vel'] for data in self.odom_data)
        total_angular = sum(data['angular_vel'] for data in self.odom_data)
        
        if total_angular / len(self.odom_data) > 0.3:
            print("⚠️ 频繁旋转运动 - 容易产生累积误差")
        
        if total_linear / len(self.odom_data) > 0.5:
            print("⚠️ 高速运动 - 可能影响扫描匹配精度")
        
        # 检查是否有回环
        positions = [(data['x'], data['y']) for data in self.odom_data]
        if self.detect_loop_closure(positions):
            print("✅ 检测到回环运动 - 有助于减少偏移")
        else:
            print("⚠️ 未检测到回环 - 建议回到起始位置")
    
    def detect_loop_closure(self, positions):
        """检测是否有回环"""
        if len(positions) < 20:
            return False
        
        start_pos = positions[0]
        for i, pos in enumerate(positions[10:], 10):
            distance = math.sqrt((pos[0] - start_pos[0])**2 + (pos[1] - start_pos[1])**2)
            if distance < 0.5:  # 回到起点附近
                return True
        return False
    
    def provide_solutions(self):
        """提供解决方案"""
        print(f"\n🔧 4. 解决方案建议")
        print("-" * 40)
        
        solutions = []
        
        # 基于分析结果提供建议
        if self.scan_quality_scores and np.mean(self.scan_quality_scores) < 70:
            solutions.extend([
                "💡 改善激光扫描环境:",
                "   - 在有更多障碍物和特征的区域建图",
                "   - 避免在空旷或特征单一的环境建图",
                "   - 检查激光雷达是否被遮挡"
            ])
        
        if self.total_distance > 0:
            solutions.extend([
                "💡 优化建图策略:",
                "   - 降低移动速度 (< 0.3 m/s)",
                "   - 减少快速旋转，使用平滑转弯",
                "   - 定期返回已知区域形成回环"
            ])
        
        solutions.extend([
            "💡 参数调优:",
            "   - 调整SLAM算法参数",
            "   - 优化里程计校正系数",
            "   - 检查IMU数据融合设置"
        ])
        
        solutions.extend([
            "💡 硬件检查:",
            "   - 确认轮子无打滑",
            "   - 检查编码器精度",
            "   - 验证激光雷达标定"
        ])
        
        for solution in solutions:
            print(solution)
        
        print(f"\n📋 立即可执行的改进措施:")
        print("1. 重新建图时降低速度")
        print("2. 在特征丰富的环境建图") 
        print("3. 形成回环路径")
        print("4. 使用之前计算的里程计校正系数")

def main():
    rclpy.init()
    analyzer = MapDriftAnalyzer()
    
    try:
        print("🔍 地图偏移分析工具")
        print("=" * 50)
        print("正在收集数据，请控制机器人移动...")
        print("建议:")
        print("- 在当前环境中移动30-60秒")
        print("- 包含前进、后退、旋转等动作")
        print("- 尝试形成回环路径")
        print("按 Ctrl+C 停止收集并查看分析结果")
        print("=" * 50)
        
        # 收集数据
        start_time = time.time()
        while rclpy.ok():
            rclpy.spin_once(analyzer, timeout_sec=0.1)
            
            # 显示收集进度
            elapsed = time.time() - start_time
            if int(elapsed) % 10 == 0 and elapsed > 0:
                print(f"已收集 {elapsed:.0f} 秒数据...")
                
    except KeyboardInterrupt:
        print("\n停止数据收集，开始分析...")
        analyzer.analyze_drift_causes()
        
    finally:
        analyzer.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()



























