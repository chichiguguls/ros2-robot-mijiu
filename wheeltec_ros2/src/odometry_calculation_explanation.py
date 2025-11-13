#!/usr/bin/env python3
"""
里程计计算原理说明 - 针对18cm直径轮子
"""
import math

def explain_odometry_calculation():
    """
    解释里程计计算原理和轮子参数的作用
    """
    print("🔬 里程计计算原理详解")
    print("=" * 50)
    
    # 轮子参数
    wheel_diameter_cm = 18.0  # 用户实际轮子直径
    wheel_radius_m = wheel_diameter_cm / 100.0 / 2.0  # 转换为半径（米）
    wheel_circumference = 2 * math.pi * wheel_radius_m
    
    print(f"📏 轮子物理参数:")
    print(f"   轮子直径: {wheel_diameter_cm} cm")
    print(f"   轮子半径: {wheel_radius_m:.3f} m")
    print(f"   轮子周长: {wheel_circumference:.3f} m")
    
    print(f"\n⚙️ 里程计计算过程:")
    print(f"1. 编码器计数 → 轮子转动角度")
    print(f"2. 轮子转动角度 × 轮子半径 = 线性距离")
    print(f"3. 左右轮距离差 ÷ 轮间距 = 旋转角度")
    
    print(f"\n🧮 计算公式:")
    print(f"线性距离 = 编码器计数 × (2π / 编码器每圈脉冲数) × 轮子半径")
    print(f"速度 = 线性距离 / 时间间隔")
    print(f"位置X += 速度 × cos(当前角度) × 时间间隔")
    print(f"位置Y += 速度 × sin(当前角度) × 时间间隔")
    
    # 示例计算
    print(f"\n📊 示例计算 (假设轮子转1圈):")
    distance_per_revolution = wheel_circumference
    print(f"轮子转1圈 = 前进 {distance_per_revolution:.3f} m")
    
    # 不同速度下的转数
    speeds = [0.1, 0.2, 0.5]  # m/s
    print(f"\n🚗 不同速度下的轮子转速:")
    for speed in speeds:
        rps = speed / wheel_circumference  # 每秒转数
        rpm = rps * 60  # 每分钟转数
        print(f"   {speed} m/s = {rps:.2f} 转/秒 = {rpm:.1f} RPM")
    
    # 3米距离需要的转数
    target_distance = 3.0
    revolutions_needed = target_distance / wheel_circumference
    print(f"\n🎯 前进3米需要:")
    print(f"   轮子转动: {revolutions_needed:.2f} 圈")
    print(f"   角度: {revolutions_needed * 360:.1f} 度")
    
    print(f"\n⚠️ 可能的误差来源:")
    print(f"1. 轮子半径参数不准确 (当前可能不是 {wheel_radius_m:.3f}m)")
    print(f"2. 编码器分辨率误差")
    print(f"3. 轮子打滑")
    print(f"4. 地面摩擦系数变化")
    print(f"5. 轮子磨损改变直径")
    
    print(f"\n🔧 校准建议:")
    print(f"1. 确认代码中的轮子半径参数")
    print(f"2. 实际测量轮子直径(包括轮胎)")
    print(f"3. 进行直线距离校准测试")
    print(f"4. 调整里程计缩放因子")

def calculate_distance_from_encoder(encoder_ticks, ticks_per_revolution, wheel_radius):
    """
    从编码器计数计算距离
    """
    revolutions = encoder_ticks / ticks_per_revolution
    distance = revolutions * 2 * math.pi * wheel_radius
    return distance

def main():
    explain_odometry_calculation()
    
    print(f"\n" + "=" * 50)
    print(f"💡 对于你的18cm直径轮子:")
    wheel_radius = 0.09  # 18cm直径 = 9cm半径 = 0.09m
    
    # 假设的编码器参数（需要确认实际值）
    assumed_ticks_per_rev = 1600  # 常见值，需要确认
    
    print(f"推荐配置:")
    print(f"wheel_radius: {wheel_radius}")
    print(f"wheel_diameter: 0.18")
    print(f"wheel_circumference: {2 * math.pi * wheel_radius:.3f} m")
    
    print(f"\n如果里程计显示的距离与实际不符:")
    print(f"1. 检查机器人代码中的轮子半径参数")
    print(f"2. 运行校准测试: python3 src/odometry_calibration_test.py")
    print(f"3. 调整缩放因子修正误差")

if __name__ == '__main__':
    main()



























