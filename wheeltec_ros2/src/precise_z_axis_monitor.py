#!/usr/bin/env python3
"""
精细Z轴旋转监测脚本
专用于两轮差速车的角度校准
配合 ros2 run wheeltec_robot_keyboard wheeltec_keyboard 使用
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
import time

class PreciseZAxisMonitor(Node):
    def __init__(self):
        super().__init__('precise_z_axis_monitor')
        
        # 订阅里程计
        self.odom_sub = self.create_subscription(
            Odometry, '/odom_combined', self.odom_callback, 10)
        
        self.start_pose = None
        self.current_pose = None
        self.got_start = False
        self.monitoring = False
        
        # 数据记录
        self.angle_history = []
        self.time_history = []
        self.start_time = None
        
        # 保存终端设置
        self.old_settings = termios.tcgetattr(sys.stdin)
        
        self.get_logger().info("🔄 精细Z轴旋转监测工具已启动")
        self.get_logger().info("配合 wheeltec_keyboard 使用")
        self.get_logger().info("等待里程计数据...")
        
    def odom_callback(self, msg):
        self.current_pose = msg.pose.pose
        if not self.got_start:
            self.got_start = True
            self.get_logger().info("✅ 里程计数据接收正常")
        
        # 如果在监测状态，记录角度历史
        if self.monitoring and self.start_pose:
            current_time = time.time()
            current_yaw = self.get_yaw_from_quaternion(self.current_pose.orientation)
            start_yaw = self.get_yaw_from_quaternion(self.start_pose.orientation)
            
            # 计算累积角度变化
            delta_yaw = self.calculate_accumulated_angle(current_yaw, start_yaw)
            
            self.angle_history.append(delta_yaw)
            self.time_history.append(current_time - self.start_time)
    
    def get_yaw_from_quaternion(self, quaternion):
        """四元数转欧拉角（高精度）"""
        x, y, z, w = quaternion.x, quaternion.y, quaternion.z, quaternion.w
        
        # 归一化四元数
        norm = math.sqrt(x*x + y*y + z*z + w*w)
        if norm > 0:
            x, y, z, w = x/norm, y/norm, z/norm, w/norm
        
        siny_cosp = 2 * (w * z + x * y)
        cosy_cosp = 1 - 2 * (y * y + z * z)
        return math.atan2(siny_cosp, cosy_cosp)
    
    def calculate_accumulated_angle(self, current_yaw, start_yaw):
        """计算累积角度变化（处理多圈旋转）"""
        if len(self.angle_history) == 0:
            # 第一次记录
            delta = current_yaw - start_yaw
            if delta > math.pi:
                delta -= 2 * math.pi
            elif delta < -math.pi:
                delta += 2 * math.pi
            return delta
        
        # 基于上一次的累积角度计算
        last_accumulated = self.angle_history[-1]
        
        # 计算这次的原始差值
        raw_delta = current_yaw - start_yaw
        
        # 找到最接近上次累积角度的等效角度
        possible_deltas = [
            raw_delta,
            raw_delta + 2 * math.pi,
            raw_delta - 2 * math.pi,
            raw_delta + 4 * math.pi,
            raw_delta - 4 * math.pi
        ]
        
        # 选择与上次累积角度差异最小的
        best_delta = min(possible_deltas, key=lambda x: abs(x - last_accumulated))
        
        return best_delta
    
    def start_monitoring(self):
        """开始监测"""
        if not self.got_start:
            print("❌ 未接收到里程计数据，请检查机器人状态")
            return
        
        self.start_pose = self.current_pose
        self.monitoring = True
        self.start_time = time.time()
        self.angle_history = []
        self.time_history = []
        
        start_yaw = self.get_yaw_from_quaternion(self.start_pose.orientation)
        
        print("\n" + "="*70)
        print("🔄 开始精细监测Z轴旋转")
        print("="*70)
        print(f"📍 初始角度: {math.degrees(start_yaw):.3f}° ({start_yaw:.6f} rad)")
        print("\n💡 现在可以用 wheeltec_keyboard 控制机器人旋转")
        print("💡 支持多圈旋转监测，精度可达0.001度")
        print("💡 完成旋转后，按 'p' 键停止监测并查看详细结果")
        print("💡 实时显示格式: [累积角度] [角速度] [圈数]")
        print("-"*70)
    
    def stop_monitoring_and_analyze(self):
        """停止监测并详细分析结果"""
        if not self.monitoring or not self.start_pose:
            print("❌ 监测未开始或数据无效")
            return
        
        self.monitoring = False
        
        if len(self.angle_history) == 0:
            print("❌ 未记录到角度数据")
            return
        
        # 获取最终角度
        final_accumulated_angle = self.angle_history[-1]
        total_time = self.time_history[-1]
        
        # 计算统计信息
        max_angle = max(self.angle_history)
        min_angle = min(self.angle_history)
        total_rotation = abs(final_accumulated_angle)
        full_rotations = int(total_rotation / (2 * math.pi))
        remaining_angle = total_rotation % (2 * math.pi)
        
        # 计算平均角速度
        if total_time > 0:
            avg_angular_velocity = final_accumulated_angle / total_time
        else:
            avg_angular_velocity = 0
        
        print("\n" + "="*70)
        print("📊 Z轴旋转详细分析结果")
        print("="*70)
        
        print(f"⏱️ 监测时间: {total_time:.2f} 秒")
        print(f"📊 数据点数: {len(self.angle_history)} 个")
        
        print(f"\n🔄 旋转统计:")
        print(f"   累积旋转角度: {math.degrees(final_accumulated_angle):.3f}° ({final_accumulated_angle:.6f} rad)")
        print(f"   绝对旋转量:   {math.degrees(total_rotation):.3f}° ({total_rotation:.6f} rad)")
        print(f"   完整圈数:     {full_rotations} 圈")
        print(f"   剩余角度:     {math.degrees(remaining_angle):.3f}° ({remaining_angle:.6f} rad)")
        print(f"   旋转方向:     {'逆时针 ↺' if final_accumulated_angle > 0 else '顺时针 ↻'}")
        
        print(f"\n📈 运动特性:")
        print(f"   平均角速度:   {math.degrees(avg_angular_velocity):.3f}°/s ({avg_angular_velocity:.6f} rad/s)")
        print(f"   最大累积角度: {math.degrees(max_angle):.3f}° ({max_angle:.6f} rad)")
        print(f"   最小累积角度: {math.degrees(min_angle):.3f}° ({min_angle:.6f} rad)")
        
        # 常见角度检测
        self.detect_common_angles(final_accumulated_angle)
        
        # 等待用户输入实际值进行校准
        self.calculate_z_correction(final_accumulated_angle)
    
    def detect_common_angles(self, measured_angle):
        """检测是否接近常见角度"""
        common_angles_deg = [30, 45, 60, 90, 120, 135, 150, 180, 270, 360, 450, 540, 720, 1080]
        common_angles_rad = [math.radians(deg) for deg in common_angles_deg]
        
        measured_abs = abs(measured_angle)
        
        print(f"\n🎯 角度识别:")
        closest_matches = []
        
        for i, target_rad in enumerate(common_angles_rad):
            error_rad = abs(measured_abs - target_rad)
            error_deg = math.degrees(error_rad)
            
            if error_deg < 5.0:  # 误差小于5度
                closest_matches.append((common_angles_deg[i], error_deg))
        
        if closest_matches:
            print("   可能的目标角度:")
            for target_deg, error_deg in sorted(closest_matches, key=lambda x: x[1]):
                print(f"     {target_deg}° (误差: {error_deg:.2f}°)")
        else:
            print("   未识别到常见角度，可能是自定义角度")
    
    def calculate_z_correction(self, odom_angle_rad):
        """根据用户输入计算Z轴校正系数"""
        print("\n" + "="*70)
        print("🔧 Z轴校正系数计算")
        print("="*70)
        
        print(f"📐 里程计测量结果:")
        print(f"   角度: {math.degrees(odom_angle_rad):.3f}° ({odom_angle_rad:.6f} rad)")
        
        if abs(odom_angle_rad) < 0.01:  # 角度变化太小
            print("⚠️ 角度变化太小，无法进行精确校正")
            return
        
        print(f"\n📝 请输入实际旋转角度:")
        print(f"提示: 如果你控制机器人旋转了特定角度，请准确输入")
        
        try:
            print("\n选择输入方式:")
            print("1. 输入度数 (例如: 90, 180, 360)")
            print("2. 输入弧度 (例如: 1.5708, 3.1416)")
            print("3. 输入圈数 (例如: 0.25, 0.5, 1.0)")
            
            choice = input("选择 [1/2/3]: ").strip()
            
            if choice == "1":
                actual_degrees = float(input("实际旋转角度 (度): "))
                actual_rad = math.radians(actual_degrees)
            elif choice == "2":
                actual_rad = float(input("实际旋转角度 (弧度): "))
                actual_degrees = math.degrees(actual_rad)
            elif choice == "3":
                actual_turns = float(input("实际旋转圈数: "))
                actual_rad = actual_turns * 2 * math.pi
                actual_degrees = actual_turns * 360
            else:
                print("❌ 选择无效，跳过校正")
                return
            
            # 处理旋转方向
            if odom_angle_rad < 0:
                actual_rad = -abs(actual_rad)
            else:
                actual_rad = abs(actual_rad)
            
            # 计算校正系数
            z_correction = actual_rad / odom_angle_rad
            error_percent = abs(1 - z_correction) * 100
            
            print(f"\n✅ Z轴校正分析:")
            print(f"   实际角度:     {actual_degrees:.3f}° ({actual_rad:.6f} rad)")
            print(f"   里程计角度:   {math.degrees(odom_angle_rad):.3f}° ({odom_angle_rad:.6f} rad)")
            print(f"   误差百分比:   {error_percent:.2f}%")
            print(f"   校正系数:     {z_correction:.6f}")
            
            print(f"\n🔧 建议配置:")
            print(f"   'odom_z_scale_positive': {z_correction:.6f},")
            print(f"   'odom_z_scale_negative': {z_correction:.6f},")
            
            # 精度评估
            if error_percent < 1:
                print(f"   ✅ 精度评估: 优秀 (误差<1%)")
            elif error_percent < 3:
                print(f"   ⚠️ 精度评估: 良好 (误差<3%)")
            elif error_percent < 5:
                print(f"   ⚠️ 精度评估: 一般 (误差<5%)")
            else:
                print(f"   ❌ 精度评估: 需要关注 (误差>5%)")
                
        except ValueError:
            print("❌ 输入格式错误，跳过校正")
        except Exception as e:
            print(f"❌ 计算错误: {e}")
        
        print(f"\n📝 配置文件位置:")
        print(f"src/turn_on_wheeltec_robot/launch/base_serial.launch.py")
    
    def run_monitor(self):
        """运行监测器"""
        print("\n🔄 精细Z轴旋转监测工具")
        print("="*60)
        print("🎮 配合使用: ros2 run wheeltec_robot_keyboard wheeltec_keyboard")
        print("="*60)
        print("使用说明:")
        print("1. 在另一个终端启动: ros2 run wheeltec_robot_keyboard wheeltec_keyboard")
        print("2. 按 's' - 开始监测角度")
        print("3. 用键盘控制机器人旋转 (a/d键或左右方向键)")
        print("4. 按 'p' - 停止监测并计算精确校正系数")
        print("5. 按 'r' - 重置监测（清除当前数据）")
        print("6. 按 'q' - 退出程序")
        print("="*60)
        print("💡 支持: 多圈旋转、亚度级精度、实时角速度显示")
        print("="*60)
        
        # 设置非阻塞输入
        tty.setraw(sys.stdin.fileno())
        
        try:
            while rclpy.ok():
                rclpy.spin_once(self, timeout_sec=0.05)
                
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
                    elif key.lower() == 'r':
                        if self.monitoring:
                            self.start_monitoring()  # 重新开始
                            print("\n🔄 监测已重置")
                        else:
                            print("\n⚠️ 未在监测状态")
                    elif key.lower() == 'q':
                        print("\n👋 退出Z轴监测程序")
                        break
                
                # 实时显示（高频更新）
                if self.monitoring and self.current_pose and self.start_pose:
                    if len(self.angle_history) > 0:
                        current_angle = self.angle_history[-1]
                        full_rotations = int(abs(current_angle) / (2 * math.pi))
                        
                        # 计算实时角速度
                        if len(self.angle_history) >= 2:
                            dt = self.time_history[-1] - self.time_history[-2]
                            if dt > 0:
                                angular_vel = (self.angle_history[-1] - self.angle_history[-2]) / dt
                            else:
                                angular_vel = 0
                        else:
                            angular_vel = 0
                        
                        # 清除行并显示精细数据
                        direction = "↺" if current_angle > 0 else "↻"
                        print(f"\r🔄 {math.degrees(current_angle):+8.2f}° {direction} | {math.degrees(angular_vel):+6.1f}°/s | {full_rotations}圈 [s:开始 p:停止 r:重置 q:退出]", 
                              end="", flush=True)
                        
        finally:
            # 恢复终端设置
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.old_settings)

def main():
    rclpy.init()
    monitor = PreciseZAxisMonitor()
    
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



























