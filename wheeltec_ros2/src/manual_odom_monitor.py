#!/usr/bin/env python3
"""
手动里程计监测脚本
用于两轮差速车的X轴和Z轴校准
支持键盘控制期间的实时监测
"""
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
import math
import threading
import sys
import select
import tty
import termios

class ManualOdomMonitor(Node):
    def __init__(self):
        super().__init__('manual_odom_monitor')
        
        # 订阅里程计
        self.odom_sub = self.create_subscription(
            Odometry, '/odom_combined', self.odom_callback, 10)
        
        self.start_pose = None
        self.current_pose = None
        self.got_start = False
        self.monitoring = False
        
        # 保存终端设置
        self.old_settings = termios.tcgetattr(sys.stdin)
        
        self.get_logger().info("🔧 手动里程计监测工具已启动")
        self.get_logger().info("等待里程计数据...")
        
    def odom_callback(self, msg):
        self.current_pose = msg.pose.pose
        if not self.got_start:
            self.got_start = True
            self.get_logger().info("✅ 里程计数据接收正常")
    
    def get_yaw_from_quaternion(self, quaternion):
        """四元数转欧拉角"""
        x, y, z, w = quaternion.x, quaternion.y, quaternion.z, quaternion.w
        siny_cosp = 2 * (w * z + x * y)
        cosy_cosp = 1 - 2 * (y * y + z * z)
        return math.atan2(siny_cosp, cosy_cosp)
    
    def start_monitoring(self):
        """开始监测"""
        if not self.got_start:
            print("❌ 未接收到里程计数据，请检查机器人状态")
            return
        
        self.start_pose = self.current_pose
        self.monitoring = True
        
        start_x = self.start_pose.position.x
        start_y = self.start_pose.position.y
        start_yaw = self.get_yaw_from_quaternion(self.start_pose.orientation)
        
        print("\n" + "="*60)
        print("🚗 开始监测里程计变化")
        print("="*60)
        print(f"📍 初始位置:")
        print(f"   X: {start_x:.6f} m")
        print(f"   Y: {start_y:.6f} m") 
        print(f"   Z: {start_yaw:.6f} rad ({math.degrees(start_yaw):.2f}°)")
        print("\n💡 现在可以用键盘控制机器人移动")
        print("💡 完成移动后，按 'p' 键停止监测并查看结果")
        print("-"*60)
    
    def stop_monitoring_and_analyze(self):
        """停止监测并分析结果"""
        if not self.monitoring or not self.start_pose:
            print("❌ 监测未开始或数据无效")
            return
        
        self.monitoring = False
        
        # 计算变化量
        start_x = self.start_pose.position.x
        start_y = self.start_pose.position.y
        start_yaw = self.get_yaw_from_quaternion(self.start_pose.orientation)
        
        current_x = self.current_pose.position.x
        current_y = self.current_pose.position.y
        current_yaw = self.get_yaw_from_quaternion(self.current_pose.orientation)
        
        delta_x = current_x - start_x
        delta_y = current_y - start_y
        delta_yaw = current_yaw - start_yaw
        
        # 处理角度跨越±π的情况
        if delta_yaw > math.pi:
            delta_yaw -= 2 * math.pi
        elif delta_yaw < -math.pi:
            delta_yaw += 2 * math.pi
        
        print("\n" + "="*60)
        print("📊 里程计监测结果")
        print("="*60)
        print(f"📍 起始位置:")
        print(f"   X: {start_x:.6f} m")
        print(f"   Y: {start_y:.6f} m")
        print(f"   Z: {start_yaw:.6f} rad ({math.degrees(start_yaw):.2f}°)")
        
        print(f"\n📍 结束位置:")
        print(f"   X: {current_x:.6f} m")
        print(f"   Y: {current_y:.6f} m")
        print(f"   Z: {current_yaw:.6f} rad ({math.degrees(current_yaw):.2f}°)")
        
        print(f"\n📏 里程计变化量:")
        print(f"   ΔX: {delta_x:.6f} m")
        print(f"   ΔY: {delta_y:.6f} m")
        print(f"   ΔZ: {delta_yaw:.6f} rad ({math.degrees(delta_yaw):.2f}°)")
        
        # 等待用户输入实际值进行校准
        self.calculate_corrections(delta_x, delta_y, delta_yaw)
    
    def calculate_corrections(self, odom_delta_x, odom_delta_y, odom_delta_z):
        """根据用户输入计算校正系数"""
        print("\n" + "="*60)
        print("🔧 校正系数计算")
        print("="*60)
        
        # X轴校正
        print(f"\n📐 X轴校正计算:")
        print(f"里程计显示X变化: {odom_delta_x:.6f} m")
        
        if abs(odom_delta_x) > 0.001:  # 有明显的X轴移动
            try:
                actual_x_str = input("请输入实际X轴移动距离(米，例如 1.0 或 -0.5): ")
                actual_x = float(actual_x_str)
                
                if abs(actual_x) > 0.001:
                    x_correction = actual_x / odom_delta_x
                    print(f"✅ X轴校正系数: {x_correction:.6f}")
                    print(f"   建议设置: 'odom_x_scale': {x_correction:.6f}")
                else:
                    print("⚠️ 实际X轴移动太小，跳过校正")
            except ValueError:
                print("❌ 输入格式错误，跳过X轴校正")
        else:
            print("⚠️ X轴无明显变化，跳过校正")
        
        # Z轴校正
        print(f"\n🔄 Z轴校正计算:")
        print(f"里程计显示Z变化: {odom_delta_z:.6f} rad ({math.degrees(odom_delta_z):.2f}°)")
        
        if abs(odom_delta_z) > 0.01:  # 有明显的Z轴旋转
            try:
                print("请选择角度输入方式:")
                print("1. 输入弧度 (例如: 3.14159)")
                print("2. 输入度数 (例如: 180)")
                choice = input("选择 [1/2]: ").strip()
                
                if choice == "1":
                    actual_z_str = input("请输入实际Z轴旋转角度(弧度，例如 3.14159 或 -1.57): ")
                    actual_z = float(actual_z_str)
                elif choice == "2":
                    actual_z_degrees = float(input("请输入实际Z轴旋转角度(度数，例如 180 或 -90): "))
                    actual_z = math.radians(actual_z_degrees)
                else:
                    print("❌ 选择无效，跳过Z轴校正")
                    return
                
                if abs(actual_z) > 0.01:
                    z_correction = actual_z / odom_delta_z
                    print(f"✅ Z轴校正系数: {z_correction:.6f}")
                    print(f"   建议设置:")
                    print(f"   'odom_z_scale_positive': {z_correction:.6f}")
                    print(f"   'odom_z_scale_negative': {z_correction:.6f}")
                else:
                    print("⚠️ 实际Z轴旋转太小，跳过校正")
            except ValueError:
                print("❌ 输入格式错误，跳过Z轴校正")
        else:
            print("⚠️ Z轴无明显变化，跳过校正")
        
        print(f"\n📝 配置文件位置:")
        print(f"src/turn_on_wheeltec_robot/launch/base_serial.launch.py")
        
        print(f"\n🔄 修改后需要执行:")
        print(f"colcon build --packages-select turn_on_wheeltec_robot")
        print(f"source install/setup.bash")
    
    def run_monitor(self):
        """运行监测器"""
        print("\n🔧 手动里程计监测工具")
        print("="*50)
        print("使用说明:")
        print("1. 确保机器人正常运行")
        print("2. 启动键盘控制节点 (如 teleop_twist_keyboard)")
        print("3. 按 's' 开始监测")
        print("4. 用键盘控制机器人移动")
        print("5. 按 'p' 停止监测并计算校正系数")
        print("6. 按 'q' 退出程序")
        print("="*50)
        
        # 设置非阻塞输入
        tty.setraw(sys.stdin.fileno())
        
        try:
            while rclpy.ok():
                rclpy.spin_once(self, timeout_sec=0.1)
                
                # 检查键盘输入
                if select.select([sys.stdin], [], [], 0) == ([sys.stdin], [], []):
                    key = sys.stdin.read(1)
                    
                    if key.lower() == 's':
                        self.start_monitoring()
                    elif key.lower() == 'p':
                        if self.monitoring:
                            # 恢复终端设置进行输入
                            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.old_settings)
                            self.stop_monitoring_and_analyze()
                            # 重新设置原始模式
                            tty.setraw(sys.stdin.fileno())
                        else:
                            print("\n⚠️ 未在监测状态，请先按 's' 开始监测")
                    elif key.lower() == 'q':
                        print("\n👋 退出监测程序")
                        break
                
                # 实时显示当前状态（如果在监测中）
                if self.monitoring and self.current_pose and self.start_pose:
                    current_x = self.current_pose.position.x
                    current_y = self.current_pose.position.y
                    current_yaw = self.get_yaw_from_quaternion(self.current_pose.orientation)
                    
                    start_x = self.start_pose.position.x
                    start_y = self.start_pose.position.y
                    start_yaw = self.get_yaw_from_quaternion(self.start_pose.orientation)
                    
                    delta_x = current_x - start_x
                    delta_y = current_y - start_y
                    delta_yaw = current_yaw - start_yaw
                    
                    # 处理角度跨越
                    if delta_yaw > math.pi:
                        delta_yaw -= 2 * math.pi
                    elif delta_yaw < -math.pi:
                        delta_yaw += 2 * math.pi
                    
                    # 清除当前行并显示实时数据
                    print(f"\r📊 实时: ΔX={delta_x:.3f}m, ΔZ={delta_yaw:.3f}rad({math.degrees(delta_yaw):.1f}°) [按p停止]", end="", flush=True)
                        
        finally:
            # 恢复终端设置
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.old_settings)

def main():
    rclpy.init()
    monitor = ManualOdomMonitor()
    
    try:
        # 等待里程计数据
        while not monitor.got_start and rclpy.ok():
            rclpy.spin_once(monitor, timeout_sec=0.5)
        
        if monitor.got_start:
            monitor.run_monitor()
        else:
            print("❌ 未接收到里程计数据，请检查机器人状态")
            
    except KeyboardInterrupt:
        print("\n👋 程序被中断")
    finally:
        monitor.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()



























