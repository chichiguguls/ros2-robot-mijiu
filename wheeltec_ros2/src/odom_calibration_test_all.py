#!/usr/bin/env python3
"""
完整的里程计校准测试脚本
分别测试X轴前进、Y轴左移、Z轴旋转的精度
自动计算校正系数
"""
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
import math
import time

class OdomCalibrationTestAll(Node):
    def __init__(self):
        super().__init__('odom_calibration_test_all')
        
        # 订阅里程计
        self.odom_sub = self.create_subscription(
            Odometry, '/odom_combined', self.odom_callback, 10)
        
        # 发布速度命令
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        
        self.start_pose = None
        self.current_pose = None
        self.got_start = False
        
        self.get_logger().info("🔧 里程计完整校准测试工具")
        
    def odom_callback(self, msg):
        self.current_pose = msg.pose.pose
        if not self.got_start:
            self.start_pose = msg.pose.pose
            self.got_start = True
            self.get_logger().info("✅ 获取里程计数据完成")
    
    def get_yaw_from_quaternion(self, quaternion):
        """四元数转欧拉角"""
        x, y, z, w = quaternion.x, quaternion.y, quaternion.z, quaternion.w
        siny_cosp = 2 * (w * z + x * y)
        cosy_cosp = 1 - 2 * (y * y + z * z)
        return math.atan2(siny_cosp, cosy_cosp)
    
    def reset_start_pose(self):
        """重置起始位置"""
        self.start_pose = self.current_pose
        self.get_logger().info("🔄 重置起始位置")
    
    def test_x_axis_forward(self):
        """测试X轴前进1米"""
        self.get_logger().info("\n" + "="*60)
        self.get_logger().info("🚗 测试1: X轴前进1米")
        self.get_logger().info("="*60)
        
        if not self.got_start:
            self.get_logger().error("未获取到里程计数据")
            return None
        
        # 重置起始位置
        self.reset_start_pose()
        start_x = self.start_pose.position.x
        
        # 前进1米 (0.1 m/s × 10秒)
        self.get_logger().info("📍 开始前进1米测试...")
        self.get_logger().info("   速度: 0.1 m/s")
        self.get_logger().info("   时间: 10秒")
        self.get_logger().info("   目标: X轴 +1.000m")
        
        twist = Twist()
        twist.linear.x = 0.1
        
        start_time = time.time()
        while (time.time() - start_time) < 10.0:
            self.cmd_pub.publish(twist)
            rclpy.spin_once(self, timeout_sec=0.02)
        
        # 停止
        twist.linear.x = 0.0
        self.cmd_pub.publish(twist)
        time.sleep(1.0)
        rclpy.spin_once(self, timeout_sec=0.1)
        
        # 计算结果
        final_x = self.current_pose.position.x
        delta_x = final_x - start_x
        
        self.get_logger().info(f"\n📊 X轴前进测试结果:")
        self.get_logger().info(f"   起始X: {start_x:.6f} m")
        self.get_logger().info(f"   结束X: {final_x:.6f} m")
        self.get_logger().info(f"   里程计显示: {delta_x:.6f} m")
        self.get_logger().info(f"   目标距离: 1.000000 m")
        self.get_logger().info(f"   误差: {abs(delta_x - 1.0):.6f} m")
        
        # 判断是否需要校正
        error = abs(delta_x - 1.0)
        if error <= 0.02:
            self.get_logger().info("✅ X轴精度良好，误差在±0.02m范围内")
            return None
        else:
            correction_factor = 1.0 / delta_x
            self.get_logger().info(f"⚠️ X轴需要校正")
            self.get_logger().info(f"   建议 odom_x_scale = {correction_factor:.6f}")
            return correction_factor
    
    def test_y_axis_left(self):
        """测试Y轴左移1米（全向轮机器人）"""
        self.get_logger().info("\n" + "="*60)
        self.get_logger().info("⬅️ 测试2: Y轴左移1米")
        self.get_logger().info("="*60)
        
        if not self.got_start:
            self.get_logger().error("未获取到里程计数据")
            return None
        
        # 重置起始位置
        self.reset_start_pose()
        start_y = self.start_pose.position.y
        
        # 左移1米 (0.1 m/s × 10秒)
        self.get_logger().info("📍 开始左移1米测试...")
        self.get_logger().info("   速度: 0.1 m/s")
        self.get_logger().info("   时间: 10秒")
        self.get_logger().info("   目标: Y轴 +1.000m")
        self.get_logger().info("   注意: 仅适用于全向轮机器人")
        
        twist = Twist()
        twist.linear.y = 0.1  # 左移
        
        start_time = time.time()
        while (time.time() - start_time) < 10.0:
            self.cmd_pub.publish(twist)
            rclpy.spin_once(self, timeout_sec=0.02)
        
        # 停止
        twist.linear.y = 0.0
        self.cmd_pub.publish(twist)
        time.sleep(1.0)
        rclpy.spin_once(self, timeout_sec=0.1)
        
        # 计算结果
        final_y = self.current_pose.position.y
        delta_y = final_y - start_y
        
        self.get_logger().info(f"\n📊 Y轴左移测试结果:")
        self.get_logger().info(f"   起始Y: {start_y:.6f} m")
        self.get_logger().info(f"   结束Y: {final_y:.6f} m")
        self.get_logger().info(f"   里程计显示: {delta_y:.6f} m")
        self.get_logger().info(f"   目标距离: 1.000000 m")
        self.get_logger().info(f"   误差: {abs(delta_y - 1.0):.6f} m")
        
        # 判断是否需要校正
        error = abs(delta_y - 1.0)
        if error <= 0.02:
            self.get_logger().info("✅ Y轴精度良好，误差在±0.02m范围内")
            return None
        else:
            if abs(delta_y) < 0.001:
                self.get_logger().info("⚠️ Y轴无明显变化，可能是差速轮机器人，跳过Y轴校正")
                return None
            correction_factor = 1.0 / delta_y
            self.get_logger().info(f"⚠️ Y轴需要校正")
            self.get_logger().info(f"   建议 odom_y_scale = {correction_factor:.6f}")
            return correction_factor
    
    def test_z_axis_rotation(self):
        """测试Z轴旋转1圈(2π弧度)"""
        self.get_logger().info("\n" + "="*60)
        self.get_logger().info("🔄 测试3: Z轴逆时针旋转1圈")
        self.get_logger().info("="*60)
        
        if not self.got_start:
            self.get_logger().error("未获取到里程计数据")
            return None
        
        # 重置起始位置
        self.reset_start_pose()
        start_yaw = self.get_yaw_from_quaternion(self.start_pose.orientation)
        
        # 旋转1圈 (0.5 rad/s × 2π/0.5 = 12.57秒)
        angular_speed = 0.5  # rad/s
        rotation_time = 2 * math.pi / angular_speed  # 计算旋转一圈所需时间
        
        self.get_logger().info("📍 开始旋转1圈测试...")
        self.get_logger().info(f"   角速度: {angular_speed} rad/s")
        self.get_logger().info(f"   时间: {rotation_time:.1f}秒")
        self.get_logger().info("   目标: Z轴 +6.283rad (2π)")
        
        twist = Twist()
        twist.angular.z = angular_speed  # 逆时针旋转
        
        start_time = time.time()
        while (time.time() - start_time) < rotation_time:
            self.cmd_pub.publish(twist)
            rclpy.spin_once(self, timeout_sec=0.02)
        
        # 停止
        twist.angular.z = 0.0
        self.cmd_pub.publish(twist)
        time.sleep(1.0)
        rclpy.spin_once(self, timeout_sec=0.1)
        
        # 计算角度变化
        final_yaw = self.get_yaw_from_quaternion(self.current_pose.orientation)
        
        # 处理角度跨越±π的情况
        delta_yaw = final_yaw - start_yaw
        if delta_yaw > math.pi:
            delta_yaw -= 2 * math.pi
        elif delta_yaw < -math.pi:
            delta_yaw += 2 * math.pi
        
        # 如果是逆时针旋转，delta_yaw应该是正值
        # 但考虑到可能的多圈累积，我们计算绝对旋转量
        if delta_yaw < 0:
            delta_yaw = abs(delta_yaw)
        
        target_rotation = 2 * math.pi  # 2π弧度
        
        self.get_logger().info(f"\n📊 Z轴旋转测试结果:")
        self.get_logger().info(f"   起始角度: {math.degrees(start_yaw):.2f}° ({start_yaw:.6f} rad)")
        self.get_logger().info(f"   结束角度: {math.degrees(final_yaw):.2f}° ({final_yaw:.6f} rad)")
        self.get_logger().info(f"   里程计显示: {delta_yaw:.6f} rad ({math.degrees(delta_yaw):.2f}°)")
        self.get_logger().info(f"   目标旋转: {target_rotation:.6f} rad (360.00°)")
        self.get_logger().info(f"   误差: {abs(delta_yaw - target_rotation):.6f} rad")
        
        # 判断是否需要校正
        error = abs(delta_yaw - target_rotation)
        if error <= 0.2:
            self.get_logger().info("✅ Z轴精度良好，误差在±0.2rad范围内")
            return None
        else:
            correction_factor = target_rotation / delta_yaw
            self.get_logger().info(f"⚠️ Z轴需要校正")
            if delta_yaw > target_rotation:
                self.get_logger().info(f"   建议 odom_z_scale_positive = {correction_factor:.6f}")
                self.get_logger().info(f"   建议 odom_z_scale_negative = {correction_factor:.6f}")
            else:
                self.get_logger().info(f"   建议 odom_z_scale_positive = {correction_factor:.6f}")
                self.get_logger().info(f"   建议 odom_z_scale_negative = {correction_factor:.6f}")
            return correction_factor
    
    def print_final_summary(self, x_correction, y_correction, z_correction):
        """打印最终校正建议"""
        self.get_logger().info("\n" + "="*70)
        self.get_logger().info("📋 最终校正系数建议")
        self.get_logger().info("="*70)
        
        self.get_logger().info(f"配置文件位置:")
        self.get_logger().info(f"src/turn_on_wheeltec_robot/launch/base_serial.launch.py")
        
        self.get_logger().info(f"\n建议修改参数:")
        
        if x_correction is not None:
            self.get_logger().info(f"'odom_x_scale': {x_correction:.6f},")
        else:
            self.get_logger().info(f"'odom_x_scale': 1.0,  # X轴精度良好，无需修改")
        
        if y_correction is not None:
            self.get_logger().info(f"'odom_y_scale': {y_correction:.6f},")
        else:
            self.get_logger().info(f"'odom_y_scale': 1.0,  # Y轴精度良好，无需修改")
        
        if z_correction is not None:
            self.get_logger().info(f"'odom_z_scale_positive': {z_correction:.6f},")
            self.get_logger().info(f"'odom_z_scale_negative': {z_correction:.6f},")
        else:
            self.get_logger().info(f"'odom_z_scale_positive': 1.0,  # Z轴精度良好，无需修改")
            self.get_logger().info(f"'odom_z_scale_negative': 1.0,  # Z轴精度良好，无需修改")
        
        self.get_logger().info(f"\n修改后执行:")
        self.get_logger().info(f"colcon build --packages-select turn_on_wheeltec_robot")
        self.get_logger().info(f"source install/setup.bash")
    
    def run_all_tests(self):
        """运行所有测试"""
        if not self.got_start:
            self.get_logger().error("未获取到里程计数据")
            return
        
        self.get_logger().info("\n🚀 开始完整里程计校准测试")
        self.get_logger().info("请确保机器人周围有足够空间进行移动和旋转")
        
        corrections = {'x': None, 'y': None, 'z': None}
        
        # X轴测试
        input("\n按回车开始X轴前进1米测试...")
        corrections['x'] = self.test_x_axis_forward()
        
        # Y轴测试
        input("\n按回车开始Y轴左移1米测试 (全向轮机器人)...")
        corrections['y'] = self.test_y_axis_left()
        
        # Z轴测试
        input("\n按回车开始Z轴旋转1圈测试...")
        corrections['z'] = self.test_z_axis_rotation()
        
        # 打印最终建议
        self.print_final_summary(corrections['x'], corrections['y'], corrections['z'])

def main():
    rclpy.init()
    tester = OdomCalibrationTestAll()
    
    try:
        print("🔧 里程计完整校准测试工具")
        print("=" * 50)
        print("此工具将依次测试:")
        print("1. X轴前进1米 (目标误差 ±0.02m)")
        print("2. Y轴左移1米 (目标误差 ±0.02m)")  
        print("3. Z轴旋转1圈 (目标误差 ±0.2rad)")
        print("=" * 50)
        
        # 等待里程计数据
        while not tester.got_start and rclpy.ok():
            rclpy.spin_once(tester, timeout_sec=0.5)
        
        if tester.got_start:
            tester.run_all_tests()
        else:
            tester.get_logger().error("未获取到里程计数据，请检查机器人状态")
            
    except KeyboardInterrupt:
        tester.get_logger().info("测试被用户中断")
    finally:
        tester.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()



























