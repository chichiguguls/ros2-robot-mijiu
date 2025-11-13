#!/usr/bin/env python3
"""
检查当前系统中使用的轮子参数
分析里程计计算时实际使用的轮子半径
"""
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
import time
import math

class WheelParamChecker(Node):
    def __init__(self):
        super().__init__('wheel_param_checker')
        
        # 订阅里程计话题
        self.odom_subscription = self.create_subscription(
            Odometry,
            '/odom_combined',
            self.odom_callback,
            10
        )
        
        # 发布速度命令
        self.cmd_publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        
        self.start_pose = None
        self.current_pose = None
        self.test_running = False
        
        self.get_logger().info("轮子参数检查器已启动")
        
    def odom_callback(self, msg):
        self.current_pose = msg.pose.pose
        if self.start_pose is None:
            self.start_pose = msg.pose.pose
            self.get_logger().info("记录起始位置完成")

    def run_test(self):
        """运行轮子参数检测测试"""
        if self.start_pose is None:
            self.get_logger().warn("等待里程计数据...")
            return
            
        self.get_logger().info("开始轮子参数检测测试...")
        
        # 重置起始位置
        self.start_pose = self.current_pose
        
        # 发送固定速度命令 (0.1 m/s，前进3米)
        test_speed = 0.1  # m/s
        test_duration = 30.0  # 30秒
        expected_distance = test_speed * test_duration  # 3.0米
        
        self.get_logger().info(f"测试参数:")
        self.get_logger().info(f"  速度: {test_speed} m/s")
        self.get_logger().info(f"  时间: {test_duration} 秒")
        self.get_logger().info(f"  理论距离: {expected_distance} 米")
        
        # 发送速度命令
        twist = Twist()
        twist.linear.x = test_speed
        
        self.get_logger().info("🚗 开始前进3米测试...")
        start_time = time.time()
        while (time.time() - start_time) < test_duration:
            self.cmd_publisher.publish(twist)
            rclpy.spin_once(self, timeout_sec=0.02)  # 50Hz发布频率，更稳定
        
        # 停止机器人
        twist.linear.x = 0.0
        self.cmd_publisher.publish(twist)
        
        # 等待数据稳定
        time.sleep(1.0)
        rclpy.spin_once(self, timeout_sec=0.1)
        
        # 计算实际移动距离
        if self.current_pose and self.start_pose:
            delta_x = self.current_pose.position.x - self.start_pose.position.x
            delta_y = self.current_pose.position.y - self.start_pose.position.y
            actual_distance = math.sqrt(delta_x**2 + delta_y**2)
            
            self.get_logger().info(f"\n📊 3米前进测试结果:")
            self.get_logger().info(f"  里程计显示距离: {actual_distance:.3f} 米")
            self.get_logger().info(f"  目标距离: {expected_distance:.3f} 米")
            self.get_logger().info(f"  误差: {abs(actual_distance - expected_distance):.3f} 米")
            self.get_logger().info(f"  误差百分比: {abs(actual_distance - expected_distance)/expected_distance*100:.1f}%")
            self.get_logger().info(f"  位置变化: ΔX={delta_x:.3f}m, ΔY={delta_y:.3f}m")
            
            # 保存里程计数据用于后续对比
            self.last_odom_distance = actual_distance
            
            # 分析轮子参数
            self.analyze_wheel_params(actual_distance, expected_distance)
        
    def analyze_wheel_params(self, odom_distance, expected_distance):
        """分析当前使用的轮子参数"""
        self.get_logger().info(f"\n🔍 轮子参数分析:")
        
        if abs(odom_distance - expected_distance) < 0.01:
            self.get_logger().info("✅ 里程计非常准确！当前轮子参数正确")
            return
            
        # 计算当前配置的等效轮子半径
        error_ratio = odom_distance / expected_distance
        
        # 假设编码器和其他参数正确，只是轮子半径不对
        actual_wheel_radius = 0.09  # 18cm直径 = 9cm半径
        configured_wheel_radius = actual_wheel_radius * error_ratio
        
        self.get_logger().info(f"📏 参数推算:")
        self.get_logger().info(f"  实际轮子半径: {actual_wheel_radius:.3f} m (18cm直径)")
        self.get_logger().info(f"  当前配置等效半径: {configured_wheel_radius:.3f} m")
        self.get_logger().info(f"  配置直径: {configured_wheel_radius * 2 * 100:.1f} cm")
        
        if error_ratio > 1.0:
            self.get_logger().info(f"📈 里程计 > 实际距离")
            self.get_logger().info(f"   可能原因: STM32固件中配置的轮子直径大于实际18cm")
            self.get_logger().info(f"   当前配置可能是: {configured_wheel_radius * 2 * 100:.1f}cm直径")
        else:
            self.get_logger().info(f"📉 里程计 < 实际距离") 
            self.get_logger().info(f"   可能原因: STM32固件中配置的轮子直径小于实际18cm")
            self.get_logger().info(f"   当前配置可能是: {configured_wheel_radius * 2 * 100:.1f}cm直径")
            
        # 计算校正系数
        correction_factor = expected_distance / odom_distance
        self.get_logger().info(f"\n🔧 建议校正:")
        self.get_logger().info(f"  在base_serial.launch.py中设置:")
        self.get_logger().info(f"  'odom_x_scale': {correction_factor:.6f}")
    
    def compare_with_manual_measurement(self, measured_distance):
        """对比手动测量结果"""
        expected_distance = 3.0
        
        self.get_logger().info(f"\n📐 手动测量结果对比:")
        self.get_logger().info(f"  实际测量距离: {measured_distance:.3f} 米")
        self.get_logger().info(f"  目标距离: {expected_distance:.3f} 米")
        self.get_logger().info(f"  误差: {abs(measured_distance - expected_distance):.3f} 米")
        self.get_logger().info(f"  误差百分比: {abs(measured_distance - expected_distance)/expected_distance*100:.1f}%")
        
        if abs(measured_distance - expected_distance) < 0.05:
            self.get_logger().info("✅ 手动测量非常准确！实际运动距离正确")
        else:
            # 分析可能的问题
            if measured_distance > expected_distance:
                self.get_logger().info("📈 实际距离 > 目标距离")
                self.get_logger().info("   可能原因: 命令执行时间超出预期，或速度控制有偏差")
            else:
                self.get_logger().info("📉 实际距离 < 目标距离") 
                self.get_logger().info("   可能原因: 轮子打滑、摩擦阻力大、或机械问题")
        
        # 基于实际测量推算STM32固件中的轮子参数
        self.get_logger().info(f"\n🔍 基于实际测量的轮子参数分析:")
        
        # 如果有里程计数据，计算三者关系
        if hasattr(self, 'last_odom_distance'):
            odom_distance = self.last_odom_distance
            
            self.get_logger().info(f"  里程计显示: {odom_distance:.3f} 米")
            self.get_logger().info(f"  实际测量: {measured_distance:.3f} 米")
            self.get_logger().info(f"  目标距离: {expected_distance:.3f} 米")
            
            # 计算STM32固件等效轮子参数
            if measured_distance > 0:
                firmware_ratio = odom_distance / measured_distance
                actual_wheel_radius = 0.09  # 18cm直径
                firmware_wheel_radius = actual_wheel_radius * firmware_ratio
                
                self.get_logger().info(f"\n📊 STM32固件参数推算:")
                self.get_logger().info(f"  实际轮子半径: {actual_wheel_radius:.3f} m")
                self.get_logger().info(f"  固件等效半径: {firmware_wheel_radius:.3f} m") 
                self.get_logger().info(f"  固件等效直径: {firmware_wheel_radius*2*100:.1f} cm")
                
                # 计算最终校正系数
                final_correction = measured_distance / odom_distance
                self.get_logger().info(f"\n🎯 最终校正建议:")
                self.get_logger().info(f"  'odom_x_scale': {final_correction:.6f}")
                self.get_logger().info(f"  应用此校正后，里程计将与实际距离一致")
        else:
            self.get_logger().info("  (没有里程计数据进行对比)")
            
        # 存储测量结果
        self.manual_measured_distance = measured_distance
        
    def print_current_config(self):
        """打印当前配置信息"""
        self.get_logger().info(f"\n📋 当前系统配置分析:")
        self.get_logger().info(f"1. 里程计数据来源:")
        self.get_logger().info(f"   STM32固件 → 串口 → wheeltec_robot_node → EKF → /odom_combined")
        
        self.get_logger().info(f"\n2. 计算流程:")
        self.get_logger().info(f"   编码器脉冲 → STM32(使用固件中的轮子参数) → 速度")
        self.get_logger().info(f"   速度 → ROS节点(乘以缩放因子) → 位置积分")
        
        self.get_logger().info(f"\n3. 关键参数位置:")
        self.get_logger().info(f"   - 轮子直径: STM32固件中(无法直接查看)")
        self.get_logger().info(f"   - 编码器分辨率: STM32固件中(无法直接查看)")
        self.get_logger().info(f"   - 缩放因子: base_serial.launch.py中的odom_x_scale")

def main(args=None):
    rclpy.init(args=args)
    checker = WheelParamChecker()
    
    try:
        checker.print_current_config()
        
        # 等待里程计数据
        checker.get_logger().info("等待里程计数据...")
        while checker.start_pose is None and rclpy.ok():
            rclpy.spin_once(checker, timeout_sec=0.5)
        
        if checker.start_pose is not None:
            print("\n" + "="*60)
            print("🎯 准备进行3米前进测试")
            print("📏 请确保小车前方有足够空间(至少4米)")
            print("📐 准备好尺子或卷尺测量实际移动距离")
            print("⚠️  测试将持续30秒，以0.1m/s速度前进")
            print("="*60)
            input("\n✅ 一切准备就绪，按回车开始3米测试...")
            checker.run_test()
            
            print("\n" + "="*60)
            print("📏 请现在用尺子测量小车实际移动的距离")
            actual_measured = input("📐 请输入实际测量的距离(米，如2.85): ")
            try:
                measured_distance = float(actual_measured)
                checker.compare_with_manual_measurement(measured_distance)
            except ValueError:
                checker.get_logger().warn("输入格式错误，跳过手动测量对比")
        else:
            checker.get_logger().error("未收到里程计数据，请检查机器人是否正常运行")
            
    except KeyboardInterrupt:
        checker.get_logger().info("测试被用户中断")
    finally:
        checker.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
