#!/usr/bin/env python3
"""
分析STM32固件配置0.18m轮子直径的情况
"""
import math

def analyze_0_18m_configuration():
    """
    分析固件配置0.18m轮子直径的理论计算
    """
    print("🔍 STM32固件轮子参数分析")
    print("=" * 50)
    
    # 轮子参数
    firmware_diameter = 0.18  # 固件中配置的直径
    actual_diameter = 0.18    # 实际轮子直径
    wheel_radius = firmware_diameter / 2
    wheel_circumference = math.pi * firmware_diameter
    
    print(f"📏 轮子参数匹配情况:")
    print(f"   STM32固件配置直径: {firmware_diameter}m ({firmware_diameter*100}cm)")
    print(f"   实际轮子直径:     {actual_diameter}m ({actual_diameter*100}cm)")
    print(f"   轮子半径:         {wheel_radius:.3f}m")
    print(f"   轮子周长:         {wheel_circumference:.3f}m")
    print(f"   参数匹配度:       ✅ 完全匹配!")
    
    print(f"\n🧮 理论计算:")
    print(f"   轮子转1圈 = 前进距离: {wheel_circumference:.3f}m")
    print(f"   前进1米需要转动:      {1.0/wheel_circumference:.2f}圈")
    print(f"   前进3米需要转动:      {3.0/wheel_circumference:.2f}圈")
    
    # 不同速度下的转速
    speeds = [0.1, 0.2, 0.5]
    print(f"\n🚗 不同速度下的轮子转速:")
    for speed in speeds:
        rps = speed / wheel_circumference  # 转/秒
        rpm = rps * 60  # 转/分钟
        print(f"   {speed} m/s → {rps:.2f} 转/秒 → {rpm:.1f} RPM")
    
    print(f"\n⚖️ 当前ROS缩放因子分析:")
    print(f"   odom_x_scale: 1.0 (无缩放)")
    print(f"   odom_y_scale: 1.0 (无缩放)")
    print(f"   odom_z_scale: 1.0 (无缩放)")
    
    print(f"\n📊 理论上的里程计准确性:")
    print(f"   如果参数都正确，里程计应该非常准确")
    print(f"   前进3米命令 → 里程计应显示接近3.000米")
    
    print(f"\n⚠️ 如果里程计仍然不准确，可能原因:")
    print(f"   1. 编码器分辨率设置错误")
    print(f"   2. 轮子实际有效直径≠18cm (考虑轮胎厚度/磨损)")
    print(f"   3. 轮间距(wheelbase)参数错误")
    print(f"   4. 机械打滑或轮子变形")
    print(f"   5. 时间积分误差累积")
    
    print(f"\n🔧 下一步验证建议:")
    print(f"   1. 运行: python3 src/check_current_wheel_params.py")
    print(f"   2. 对比里程计显示 vs 实际测量距离")
    print(f"   3. 如果误差<1%，说明配置正确")
    print(f"   4. 如果误差>1%，需要检查其他参数")

def calculate_expected_accuracy():
    """
    计算预期的里程计准确性
    """
    print(f"\n📈 预期准确性分析:")
    
    # 假设的误差来源
    encoder_error = 0.001    # 编码器误差 0.1%
    mechanical_error = 0.002 # 机械误差 0.2%
    integration_error = 0.001 # 积分误差 0.1%
    
    total_error = encoder_error + mechanical_error + integration_error
    
    print(f"   编码器误差:   ±{encoder_error*100:.1f}%")
    print(f"   机械误差:     ±{mechanical_error*100:.1f}%") 
    print(f"   积分误差:     ±{integration_error*100:.1f}%")
    print(f"   总误差:       ±{total_error*100:.1f}%")
    
    # 对3米距离的影响
    distance_3m_error = 3.0 * total_error
    print(f"\n   3米距离的预期误差: ±{distance_3m_error*1000:.1f}mm")
    print(f"   里程计显示范围: {3.0-distance_3m_error:.3f}m ~ {3.0+distance_3m_error:.3f}m")

def recommend_verification_steps():
    """
    推荐验证步骤
    """
    print(f"\n🎯 验证步骤推荐:")
    print(f"=" * 50)
    
    print(f"步骤1: 基础验证")
    print(f"   python3 src/check_current_wheel_params.py")
    print(f"   → 验证3米前进的里程计准确性")
    
    print(f"\n步骤2: 多距离验证")
    print(f"   测试1米、2米、5米等不同距离")
    print(f"   → 检查误差是否线性累积")
    
    print(f"\n步骤3: 旋转测试")
    print(f"   测试原地旋转360度")
    print(f"   → 验证角度测量准确性")
    
    print(f"\n步骤4: 速度变化测试")
    print(f"   用不同速度(0.05, 0.1, 0.2 m/s)测试")
    print(f"   → 检查速度是否影响准确性")
    
    print(f"\n📋 期望结果:")
    print(f"   ✅ 误差 < 1%: 配置完美")
    print(f"   ⚠️  误差 1-3%: 需要微调")
    print(f"   ❌ 误差 > 3%: 需要深入检查")

def main():
    analyze_0_18m_configuration()
    calculate_expected_accuracy()
    recommend_verification_steps()
    
    print(f"\n💡 总结:")
    print(f"既然STM32固件配置的轮子直径与实际轮子直径都是0.18m，")
    print(f"理论上里程计应该非常准确。如果实际测试中发现较大误差，")
    print(f"那问题可能出在编码器分辨率、轮间距或机械方面。")

if __name__ == '__main__':
    main()



























