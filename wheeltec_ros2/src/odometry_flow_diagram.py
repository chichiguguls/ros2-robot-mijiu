#!/usr/bin/env python3
"""
里程计计算流程图解释
详细展示从编码器数据到最终位置的完整计算过程
"""

def print_odometry_flow():
    print("🔬 当前系统里程计计算完整流程")
    print("=" * 70)
    
    print("\n📡 【步骤1】编码器 → STM32底盘控制器")
    print("┌─────────────────────────────────────────────────┐")
    print("│ 左轮编码器: 脉冲计数 (例如: 1600脉冲/圈)         │")
    print("│ 右轮编码器: 脉冲计数 (例如: 1600脉冲/圈)         │")
    print("│                  ↓                              │")
    print("│ STM32固件计算:                                  │")
    print("│ • 左轮距离 = 脉冲数 × 轮周长 / 编码器分辨率      │")
    print("│ • 右轮距离 = 脉冲数 × 轮周长 / 编码器分辨率      │")
    print("│ • 线速度 = (左轮+右轮) / 2                      │")
    print("│ • 角速度 = (右轮-左轮) / 轮间距                 │")
    print("└─────────────────────────────────────────────────┘")
    
    print("\n📡 【步骤2】STM32 → ROS2节点 (串口通信)")
    print("┌─────────────────────────────────────────────────┐")
    print("│ 串口数据包格式:                                 │")
    print("│ [帧头][标志位][X速度高8位][X速度低8位]           │")
    print("│ [Y速度高8位][Y速度低8位][Z速度高8位][Z速度低8位] │")
    print("│ [IMU数据...][电压][校验位][帧尾]                │")
    print("│                  ↓                              │")
    print("│ 数据解析 (wheeltec_robot.cpp):                  │")
    print("│ Robot_Vel.X = Odom_Trans(高字节, 低字节)        │")
    print("│ Robot_Vel.Y = Odom_Trans(高字节, 低字节)        │")
    print("│ Robot_Vel.Z = Odom_Trans(高字节, 低字节)        │")
    print("└─────────────────────────────────────────────────┘")
    
    print("\n🔧 【步骤3】数据转换 (Odom_Trans函数)")
    print("┌─────────────────────────────────────────────────┐")
    print("│ float Odom_Trans(uint8_t High, uint8_t Low) {   │")
    print("│   short transition_16;                          │")
    print("│   transition_16 = High<<8 | Low;               │")
    print("│   // 从mm/s转换为m/s                           │")
    print("│   return (transition_16/1000) +                │")
    print("│          (transition_16%1000)*0.001;           │")
    print("│ }                                               │")
    print("│                                                 │")
    print("│ 例如: 如果STM32发送100mm/s                      │")
    print("│      → ROS收到0.1m/s                           │")
    print("└─────────────────────────────────────────────────┘")
    
    print("\n⚖️ 【步骤4】误差校正 (缩放因子)")
    print("┌─────────────────────────────────────────────────┐")
    print("│ // 里程计误差修正 (第636-641行)                 │")
    print("│ Robot_Vel.X = Robot_Vel.X * odom_x_scale;      │")
    print("│ Robot_Vel.Y = Robot_Vel.Y * odom_y_scale;      │")
    print("│ if(Robot_Vel.Z >= 0)                           │")
    print("│   Robot_Vel.Z *= odom_z_scale_positive;       │")
    print("│ else                                            │")
    print("│   Robot_Vel.Z *= odom_z_scale_negative;       │")
    print("│                                                 │")
    print("│ 当前配置值:                                     │")
    print("│ • odom_x_scale: 1.0 (X方向无缩放)              │")
    print("│ • odom_y_scale: 1.0 (Y方向无缩放)              │")
    print("│ • odom_z_scale_positive/negative: 1.0           │")
    print("└─────────────────────────────────────────────────┘")
    
    print("\n📐 【步骤5】位置积分计算 (第643-645行)")
    print("┌─────────────────────────────────────────────────┐")
    print("│ // 计算位移 (运动学积分)                        │")
    print("│ Robot_Pos.X += (Robot_Vel.X * cos(Robot_Pos.Z) │")
    print("│              - Robot_Vel.Y * sin(Robot_Pos.Z)) │")
    print("│              * Sampling_Time;                   │")
    print("│                                                 │")
    print("│ Robot_Pos.Y += (Robot_Vel.X * sin(Robot_Pos.Z) │")
    print("│              + Robot_Vel.Y * cos(Robot_Pos.Z)) │")
    print("│              * Sampling_Time;                   │")
    print("│                                                 │")
    print("│ Robot_Pos.Z += Robot_Vel.Z * Sampling_Time;    │")
    print("│                                                 │")
    print("│ 其中 Sampling_Time = 当前时间 - 上次时间        │")
    print("└─────────────────────────────────────────────────┘")
    
    print("\n📊 【步骤6】发布ROS话题")
    print("┌─────────────────────────────────────────────────┐")
    print("│ Publish_Odom(); // 发布到 /odom 话题           │")
    print("│                                                 │")
    print("│ 数据内容:                                       │")
    print("│ • header.frame_id = \"odom_combined\"           │")
    print("│ • child_frame_id = \"base_footprint\"          │")
    print("│ • pose.position.x = Robot_Pos.X                │")
    print("│ • pose.position.y = Robot_Pos.Y                │")
    print("│ • twist.linear.x = Robot_Vel.X                 │")
    print("│ • twist.angular.z = Robot_Vel.Z                │")
    print("└─────────────────────────────────────────────────┘")
    
    print("\n🔄 【步骤7】EKF滤波融合")
    print("┌─────────────────────────────────────────────────┐")
    print("│ /odom (原始里程计) + /imu/data_raw              │")
    print("│              ↓                                  │")
    print("│         EKF滤波器                               │")
    print("│              ↓                                  │")
    print("│      /odom_combined (融合后)                    │")
    print("│                                                 │")
    print("│ 这就是你在监控脚本中看到的最终里程计数据!        │")
    print("└─────────────────────────────────────────────────┘")
    
def print_18cm_wheel_analysis():
    print("\n\n🛞 【针对18cm轮子的分析】")
    print("=" * 70)
    
    import math
    wheel_diameter = 0.18  # 18cm
    wheel_radius = wheel_diameter / 2
    wheel_circumference = math.pi * wheel_diameter
    
    print(f"📏 轮子参数:")
    print(f"   • 直径: {wheel_diameter*100}cm")
    print(f"   • 半径: {wheel_radius:.3f}m") 
    print(f"   • 周长: {wheel_circumference:.3f}m")
    
    print(f"\n🔍 关键问题:")
    print(f"   1. STM32固件中配置的轮子直径是多少?")
    print(f"   2. 编码器分辨率(脉冲/圈)是多少?")
    print(f"   3. 轮间距(两轮中心距离)是多少?")
    
    print(f"\n⚠️ 如果里程计不准确，可能原因:")
    print(f"   1. 固件轮子参数 ≠ 实际18cm")
    print(f"   2. 编码器分辨率设置错误")
    print(f"   3. 轮子打滑导致编码器计数≠实际距离")
    print(f"   4. 机械磨损改变轮子有效直径")
    
    print(f"\n🔧 校准方法:")
    print(f"   • 如果里程计3.0m，实际2.7m:")
    print(f"     新缩放因子 = 1.0 × (2.7/3.0) = 0.9")
    print(f"   • 修改 base_serial.launch.py:")
    print(f"     'odom_x_scale': 0.9")

def main():
    print_odometry_flow()
    print_18cm_wheel_analysis()
    
    print(f"\n💡 测试建议:")
    print(f"1. python3 src/monitor_odometry.py  # 启动监控")
    print(f"2. python3 src/move_3m.py          # 移动3米")  
    print(f"3. 用尺子测量实际移动距离")
    print(f"4. 对比里程计显示 vs 实际距离")
    print(f"5. 计算并应用校正系数")

if __name__ == '__main__':
    main()



























