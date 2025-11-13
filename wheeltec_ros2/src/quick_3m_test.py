#!/usr/bin/env python3
"""
快速3米里程计验证测试
既然轮子参数匹配，验证里程计准确性
"""
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
import math
import time

class Quick3MeterTest(Node):
    def __init__(self):
        super().__init__('quick_3m_test')
        
        # 订阅里程计
        self.odom_sub = self.create_subscription(
            Odometry, '/odom_combined', self.odom_callback, 10)
        
        # 发布速度命令
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        
        self.start_pos = None
        self.current_pos = None
        self.got_start = False
        
        self.get_logger().info("🚗 快速3米测试 - 验证0.18m轮子配置")
        
    def odom_callback(self, msg):
        self.current_pos = msg.pose.pose
        if not self.got_start:
            self.start_pos = msg.pose.pose
            self.got_start = True
            self.get_logger().info("✅ 获取起始位置完成")
    
    def run_quick_test(self):
        """快速3米测试"""
        if not self.got_start:
            self.get_logger().warn("等待里程计数据...")
            return False
            
        # 重置起始位置
        self.start_pos = self.current_pos
        
        self.get_logger().info("🚀 开始3米快速测试...")
        self.get_logger().info("   速度: 0.1 m/s")
        self.get_logger().info("   时间: 30秒")
        self.get_logger().info("   预期: 3.000米 (轮子参数匹配)")
        
        # 执行移动
        twist = Twist()
        twist.linear.x = 0.1
        
        start_time = time.time()
        while (time.time() - start_time) < 30.0:
            self.cmd_pub.publish(twist)
            rclpy.spin_once(self, timeout_sec=0.02)
        
        # 停止
        twist.linear.x = 0.0
        self.cmd_pub.publish(twist)
        time.sleep(1.0)
        rclpy.spin_once(self, timeout_sec=0.1)
        
        # 计算结果
        if self.current_pos and self.start_pos:
            dx = self.current_pos.position.x - self.start_pos.position.x
            dy = self.current_pos.position.y - self.start_pos.position.y
            distance = math.sqrt(dx*dx + dy*dy)
            
            self.get_logger().info(f"\n📊 测试结果:")
            self.get_logger().info(f"   里程计距离: {distance:.3f}m")
            self.get_logger().info(f"   目标距离:   3.000m")
            self.get_logger().info(f"   误差:       {abs(distance-3.0):.3f}m")
            self.get_logger().info(f"   误差率:     {abs(distance-3.0)/3.0*100:.1f}%")
            
            # 分析结果
            self.analyze_result(distance)
            
        return True
    
    def analyze_result(self, measured_distance):
        """分析测试结果"""
        error = abs(measured_distance - 3.0)
        error_percent = error / 3.0 * 100
        
        self.get_logger().info(f"\n🔍 结果分析:")
        
        if error < 0.03:  # 误差<3cm
            self.get_logger().info("✅ 里程计非常准确！")
            self.get_logger().info("   0.18m轮子配置完全正确")
            self.get_logger().info("   无需调整任何参数")
            
        elif error < 0.1:  # 误差<10cm
            self.get_logger().info("⚠️ 里程计基本准确，有轻微误差")
            self.get_logger().info("   可能原因:")
            self.get_logger().info("   • 轮胎磨损或变形")
            self.get_logger().info("   • 轻微的机械打滑")
            self.get_logger().info("   • 地面摩擦系数变化")
            
            # 计算小幅校正
            correction = 3.0 / measured_distance
            self.get_logger().info(f"   建议微调: odom_x_scale = {correction:.4f}")
            
        else:  # 误差>10cm
            self.get_logger().info("❌ 里程计误差较大")
            self.get_logger().info("   虽然轮子直径配置正确，但存在其他问题:")
            
            if measured_distance > 3.0:
                self.get_logger().info("   里程计 > 实际距离，可能原因:")
                self.get_logger().info("   • 编码器分辨率设置过高")
                self.get_logger().info("   • 轮子实际有效直径小于18cm")
            else:
                self.get_logger().info("   里程计 < 实际距离，可能原因:")
                self.get_logger().info("   • 编码器分辨率设置过低") 
                self.get_logger().info("   • 轮子打滑严重")
                self.get_logger().info("   • 轮子实际有效直径大于18cm")
            
            # 计算校正系数
            correction = 3.0 / measured_distance
            self.get_logger().info(f"   校正系数: odom_x_scale = {correction:.4f}")

def main():
    rclpy.init()
    tester = Quick3MeterTest()
    
    try:
        print("🎯 快速验证0.18m轮子配置的里程计准确性")
        print("=" * 50)
        
        # 等待里程计数据
        while not tester.got_start and rclpy.ok():
            rclpy.spin_once(tester, timeout_sec=0.5)
        
        if tester.got_start:
            input("📏 确保前方有4米空间，按回车开始测试...")
            tester.run_quick_test()
        else:
            tester.get_logger().error("未获取到里程计数据")
            
    except KeyboardInterrupt:
        tester.get_logger().info("测试中断")
    finally:
        tester.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()



























