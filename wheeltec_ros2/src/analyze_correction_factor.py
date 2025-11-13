#!/usr/bin/env python3
"""
分析校正系数1.1436的含义
"""
import math

def analyze_correction_factor():
    """
    分析校正系数1.1436的含义
    """
    print("🔍 校正系数1.1436分析")
    print("=" * 50)
    
    correction_factor = 1.1436
    
    # 反推里程计与实际距离的关系
    theoretical_distance = 3.0  # 目标3米
    measured_odom_distance = theoretical_distance / correction_factor
    
    print(f"📊 测试结果推算:")
    print(f"   目标距离:         {theoretical_distance:.3f} 米")
    print(f"   里程计显示距离:   {measured_odom_distance:.3f} 米")
    print(f"   差值:             {theoretical_distance - measured_odom_distance:.3f} 米")
    print(f"   里程计误差:       {(1 - measured_odom_distance/theoretical_distance)*100:.1f}%")
    
    print(f"\n🔍 问题分析:")
    print(f"   里程计显示 < 实际距离")
    print(f"   说明机器人实际移动了3米，但里程计只记录了{measured_odom_distance:.3f}米")
    print(f"   这表明里程计'低估'了实际移动距离")
    
    # 分析可能的原因
    print(f"\n⚠️ 可能原因分析:")
    
    # 1. 编码器分辨率问题
    print(f"1. 编码器分辨率问题:")
    print(f"   当前配置可能比实际值低了{(correction_factor-1)*100:.1f}%")
    
    # 2. 轮子有效直径问题
    configured_diameter = 0.18  # STM32配置的直径
    effective_diameter = configured_diameter * correction_factor
    print(f"\n2. 轮子有效直径问题:")
    print(f"   STM32配置直径:    {configured_diameter*100:.1f} cm")
    print(f"   实际有效直径:     {effective_diameter*100:.1f} cm")
    print(f"   差值:             {(effective_diameter-configured_diameter)*100:.1f} cm")
    print(f"   可能原因: 轮胎厚度、气压、磨损等")
    
    # 3. 机械传动问题
    print(f"\n3. 机械传动问题:")
    print(f"   可能存在传动比误差或机械损耗")
    print(f"   导致编码器计数与实际轮子转动不匹配")
    
    return correction_factor, measured_odom_distance

def recommend_solutions(correction_factor):
    """
    推荐解决方案
    """
    print(f"\n🔧 解决方案:")
    print("=" * 30)
    
    print(f"方案1: 应用ROS缩放因子 (推荐)")
    print(f"   修改 base_serial.launch.py:")
    print(f"   'odom_x_scale': {correction_factor:.6f},")
    print(f"   优点: 简单快速，立即生效")
    print(f"   缺点: 治标不治本")
    
    print(f"\n方案2: 检查并修正根本原因")
    print(f"   2.1 精确测量轮子实际直径(包括轮胎):")
    effective_diameter = 0.18 * correction_factor
    print(f"       预期测量结果: {effective_diameter*100:.1f} cm")
    
    print(f"\n   2.2 检查编码器分辨率:")
    print(f"       可能需要调整STM32固件中的编码器参数")
    print(f"       当前参数可能比实际低{(correction_factor-1)*100:.1f}%")
    
    print(f"\n   2.3 检查机械传动:")
    print(f"       检查齿轮比、联轴器等传动部件")

def calculate_wheel_measurements():
    """
    计算轮子测量建议
    """
    correction_factor = 1.1436
    configured_diameter = 0.18
    effective_diameter = configured_diameter * correction_factor
    
    print(f"\n📏 轮子测量建议:")
    print("=" * 30)
    
    print(f"请精确测量你的轮子:")
    print(f"1. 轮毂直径 (不含轮胎)")
    print(f"2. 轮胎厚度")
    print(f"3. 总直径 (轮毂+轮胎)")
    print(f"4. 轮胎气压状态")
    
    print(f"\n预期测量结果:")
    print(f"   总直径应该约为: {effective_diameter*100:.1f} cm")
    print(f"   而不是配置的:   {configured_diameter*100:.1f} cm")
    print(f"   差值约:         {(effective_diameter-configured_diameter)*100:.1f} cm")
    
    print(f"\n如果测量结果确实是{effective_diameter*100:.1f}cm:")
    print(f"   需要更新STM32固件中的轮子直径参数")
    print(f"   从 {configured_diameter:.3f}m 改为 {effective_diameter:.3f}m")

def apply_correction_now():
    """
    立即应用校正的方法
    """
    correction_factor = 1.1436
    
    print(f"\n🚀 立即应用校正:")
    print("=" * 30)
    
    print(f"1. 备份当前配置:")
    print(f"   cp src/turn_on_wheeltec_robot/launch/base_serial.launch.py")
    print(f"      src/turn_on_wheeltec_robot/launch/base_serial.launch.py.backup")
    
    print(f"\n2. 修改配置文件:")
    print(f"   编辑: src/turn_on_wheeltec_robot/launch/base_serial.launch.py")
    print(f"   找到: 'odom_x_scale': 1.0,")
    print(f"   改为: 'odom_x_scale': {correction_factor:.6f},")
    
    print(f"\n3. 重新编译和加载:")
    print(f"   colcon build --packages-select turn_on_wheeltec_robot")
    print(f"   source install/setup.bash")
    
    print(f"\n4. 验证校正效果:")
    print(f"   重新运行3米测试，应该显示接近3.000米")

def main():
    correction_factor, odom_distance = analyze_correction_factor()
    recommend_solutions(correction_factor)
    calculate_wheel_measurements()
    apply_correction_now()
    
    print(f"\n💡 总结:")
    print(f"校正系数1.1436表明:")
    print(f"• 你的轮子实际有效直径约为{0.18*correction_factor*100:.1f}cm")
    print(f"• 而不是STM32配置的18cm")
    print(f"• 这{(correction_factor-1)*100:.1f}%的差异可能来自轮胎厚度或其他因素")
    print(f"• 建议先应用ROS校正因子，然后调查根本原因")

if __name__ == '__main__':
    main()



























