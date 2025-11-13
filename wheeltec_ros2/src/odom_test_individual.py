#!/usr/bin/env python3
"""
单独测试脚本 - 可以选择只测试X、Y或Z轴
"""
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
import math
import time
import sys

class IndividualOdomTest(Node):
    def __init__(self):
        super().__init__('individual_odom_test')
        
        # 订阅里程计
        self.odom_sub = self.create_subscription(
            Odometry, '/odom_combined', self.odom_callback, 10)
        
        # 发布速度命令
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        
        self.start_pose = None
        self.current_pose = None
        self.got_start = False
        
    def odom_callback(self, msg):
        self.current_pose = msg.pose.pose
        if not self.got_start:
            self.start_pose = msg.pose.pose
            self.got_start = True
    
    def get_yaw_from_quaternion(self, quaternion):
        """四元数转欧拉角"""
        x, y, z, w = quaternion.x, quaternion.y, quaternion.z, quaternion.w
        siny_cosp = 2 * (w * z + x * y)
        cosy_cosp = 1 - 2 * (y * y + z * z)
        return math.atan2(siny_cosp, cosy_cosp)
    
    def test_x_only(self):
        """只测试X轴"""
        print("🚗 X轴前进1米测试")
        print("-" * 30)
        
        self.start_pose = self.current_pose
        start_x = self.start_pose.position.x
        
        # 前进1米
        twist = Twist()
        twist.linear.x = 0.1
        
        print("开始前进...")
        start_time = time.time()
        while (time.time() - start_time) < 10.0:
            self.cmd_pub.publish(twist)
            rclpy.spin_once(self, timeout_sec=0.02)
        
        twist.linear.x = 0.0
        self.cmd_pub.publish(twist)
        time.sleep(1.0)
        rclpy.spin_once(self, timeout_sec=0.1)
        
        final_x = self.current_pose.position.x
        delta_x = final_x - start_x
        
        print(f"里程计显示: {delta_x:.6f} m")
        print(f"目标距离: 1.000000 m")
        print(f"误差: {abs(delta_x - 1.0):.6f} m")
        
        if abs(delta_x - 1.0) <= 0.02:
            print("✅ X轴精度良好")
        else:
            correction = 1.0 / delta_x
            print(f"⚠️ 建议校正: odom_x_scale = {correction:.6f}")
    
    def test_y_only(self):
        """只测试Y轴"""
        print("⬅️ Y轴左移1米测试")
        print("-" * 30)
        
        self.start_pose = self.current_pose
        start_y = self.start_pose.position.y
        
        # 左移1米
        twist = Twist()
        twist.linear.y = 0.1
        
        print("开始左移...")
        start_time = time.time()
        while (time.time() - start_time) < 10.0:
            self.cmd_pub.publish(twist)
            rclpy.spin_once(self, timeout_sec=0.02)
        
        twist.linear.y = 0.0
        self.cmd_pub.publish(twist)
        time.sleep(1.0)
        rclpy.spin_once(self, timeout_sec=0.1)
        
        final_y = self.current_pose.position.y
        delta_y = final_y - start_y
        
        print(f"里程计显示: {delta_y:.6f} m")
        print(f"目标距离: 1.000000 m")
        print(f"误差: {abs(delta_y - 1.0):.6f} m")
        
        if abs(delta_y) < 0.001:
            print("⚠️ Y轴无变化，可能是差速轮机器人")
        elif abs(delta_y - 1.0) <= 0.02:
            print("✅ Y轴精度良好")
        else:
            correction = 1.0 / delta_y
            print(f"⚠️ 建议校正: odom_y_scale = {correction:.6f}")
    
    def test_z_only(self):
        """只测试Z轴"""
        print("🔄 Z轴旋转1圈测试")
        print("-" * 30)
        
        self.start_pose = self.current_pose
        start_yaw = self.get_yaw_from_quaternion(self.start_pose.orientation)
        
        # 旋转1圈
        twist = Twist()
        twist.angular.z = 0.5
        rotation_time = 2 * math.pi / 0.5
        
        print("开始旋转...")
        start_time = time.time()
        while (time.time() - start_time) < rotation_time:
            self.cmd_pub.publish(twist)
            rclpy.spin_once(self, timeout_sec=0.02)
        
        twist.angular.z = 0.0
        self.cmd_pub.publish(twist)
        time.sleep(1.0)
        rclpy.spin_once(self, timeout_sec=0.1)
        
        final_yaw = self.get_yaw_from_quaternion(self.current_pose.orientation)
        delta_yaw = final_yaw - start_yaw
        
        # 处理角度跨越
        if delta_yaw > math.pi:
            delta_yaw -= 2 * math.pi
        elif delta_yaw < -math.pi:
            delta_yaw += 2 * math.pi
        
        if delta_yaw < 0:
            delta_yaw = abs(delta_yaw)
        
        target = 2 * math.pi
        
        print(f"里程计显示: {delta_yaw:.6f} rad ({math.degrees(delta_yaw):.2f}°)")
        print(f"目标角度: {target:.6f} rad (360.00°)")
        print(f"误差: {abs(delta_yaw - target):.6f} rad")
        
        if abs(delta_yaw - target) <= 0.2:
            print("✅ Z轴精度良好")
        else:
            correction = target / delta_yaw
            print(f"⚠️ 建议校正:")
            print(f"   odom_z_scale_positive = {correction:.6f}")
            print(f"   odom_z_scale_negative = {correction:.6f}")

def show_usage():
    print("用法:")
    print("python3 src/odom_test_individual.py [x|y|z]")
    print("")
    print("x - 测试X轴前进1米")
    print("y - 测试Y轴左移1米") 
    print("z - 测试Z轴旋转1圈")
    print("")
    print("示例:")
    print("python3 src/odom_test_individual.py x   # 只测试X轴")
    print("python3 src/odom_test_individual.py y   # 只测试Y轴")
    print("python3 src/odom_test_individual.py z   # 只测试Z轴")

def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ['x', 'y', 'z']:
        show_usage()
        return
    
    test_axis = sys.argv[1].lower()
    
    rclpy.init()
    tester = IndividualOdomTest()
    
    try:
        print(f"🔧 里程计单项测试 - {test_axis.upper()}轴")
        print("=" * 40)
        
        # 等待里程计数据
        while not tester.got_start and rclpy.ok():
            rclpy.spin_once(tester, timeout_sec=0.5)
        
        if not tester.got_start:
            print("❌ 未获取到里程计数据")
            return
        
        input("按回车开始测试...")
        
        if test_axis == 'x':
            tester.test_x_only()
        elif test_axis == 'y':
            tester.test_y_only()
        elif test_axis == 'z':
            tester.test_z_only()
            
    except KeyboardInterrupt:
        print("测试中断")
    finally:
        tester.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()



























