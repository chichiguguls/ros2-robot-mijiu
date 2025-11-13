#!/usr/bin/env python3
"""
SLAM参数优化建议工具
根据地图偏移问题提供具体的参数调整建议
"""

def analyze_slam_parameters():
    """分析和建议SLAM参数优化"""
    print("🔧 SLAM参数优化建议")
    print("=" * 60)
    
    print("\n📁 主要配置文件位置:")
    print("1. src/wheeltec_robot_slam/wheeltec_slam_toolbox/config/mapper_params_online_sync.yaml")
    print("2. src/turn_on_wheeltec_robot/launch/base_serial.launch.py")
    print("3. src/turn_on_wheeltec_robot/config/ekf.yaml")
    
    print("\n🎯 针对地图偏移的关键参数调整:")
    
    print("\n1️⃣ 里程计校正参数 (base_serial.launch.py)")
    print("-" * 50)
    print("基于之前的测试结果，应该已设置:")
    print("'odom_x_scale': 1.1436,  # 或你测试得到的值")
    print("'odom_z_scale_positive': X.XXXX,  # 根据Z轴测试结果")
    print("'odom_z_scale_negative': X.XXXX,")
    
    print("\n2️⃣ SLAM算法参数 (mapper_params_online_sync.yaml)")
    print("-" * 50)
    print("建议调整以下参数:")
    
    slam_params = {
        "# 扫描匹配参数": [
            "scan_matcher_tolerance: 0.05  # 降低匹配容差",
            "scan_matcher_travel_distance: 0.2  # 降低触发距离", 
            "scan_matcher_angular_distance: 0.3  # 降低触发角度"
        ],
        "# 回环检测参数": [
            "loop_closure_distance_threshold: 0.8  # 回环距离阈值",
            "loop_closure_angle_threshold: 0.35   # 回环角度阈值",
            "loop_closure_search_radius: 2.0      # 搜索半径"
        ],
        "# 优化参数": [
            "optimize_every_n_nodes: 1     # 每个节点都优化",
            "optimization_iterations: 3    # 增加优化迭代次数"
        ],
        "# 激光处理参数": [
            "minimum_valid_scan_time: 0.5  # 最小有效扫描时间",
            "scan_buffer_max_scan_time: 20.0  # 扫描缓冲时间"
        ]
    }
    
    for category, params in slam_params.items():
        print(f"\n{category}")
        for param in params:
            print(f"  {param}")
    
    print("\n3️⃣ EKF融合参数 (ekf.yaml)")
    print("-" * 50)
    print("odom0_config: [false, false, false,")
    print("               false, false, true,   # 只使用yaw")
    print("               true,  true,  false,  # 使用vx, vy")
    print("               false, false, true,   # 使用vyaw")
    print("               false, false, false]")
    
    print("\nimu0_config: [false, false, false,")
    print("              false, false, true,   # 只使用yaw")
    print("              false, false, false,")
    print("              false, false, true,   # 使用角速度")
    print("              true,  false, false]  # 使用加速度")

def provide_immediate_solutions():
    """提供立即可行的解决方案"""
    print("\n🚀 立即可执行的改进措施")
    print("=" * 60)
    
    solutions = [
        {
            "问题": "地图出现明显偏移和扭曲",
            "原因": "里程计误差累积 + 环境特征不足",
            "解决方案": [
                "1. 应用之前计算的里程计校正系数",
                "2. 降低建图速度至 0.1-0.2 m/s",
                "3. 在特征丰富的环境重新建图",
                "4. 形成回环路径验证地图一致性"
            ]
        },
        {
            "问题": "直线走廊区域偏移严重", 
            "原因": "激光扫描特征不足，难以匹配",
            "解决方案": [
                "1. 在走廊中放置临时参考物体",
                "2. 沿墙壁缓慢移动，保持一定距离",
                "3. 经常在有特征的区域停留校正",
                "4. 避免在走廊中快速直行"
            ]
        },
        {
            "问题": "旋转时产生扭曲",
            "原因": "角度测量误差 + 快速旋转",
            "解决方案": [
                "1. 使用精细Z轴校正系数",
                "2. 降低旋转速度至 < 30°/s",
                "3. 用多个小角度替代大角度旋转",
                "4. 在已知位置停止并校正"
            ]
        }
    ]
    
    for i, solution in enumerate(solutions, 1):
        print(f"\n{i}. {solution['问题']}")
        print(f"   原因: {solution['原因']}")
        print("   解决方案:")
        for sol in solution['解决方案']:
            print(f"     {sol}")

def create_optimized_launch_example():
    """创建优化的启动文件示例"""
    print("\n📝 优化的建图启动流程")
    print("=" * 60)
    
    print("1. 确保里程计校正已应用:")
    print("   检查 base_serial.launch.py 中的 odom_x_scale 等参数")
    
    print("\n2. 启动优化的SLAM:")
    print("   ros2 launch wheeltec_slam_toolbox wheeltec_slam_toolbox.launch.py")
    
    print("\n3. 低速建图控制:")
    print("   ros2 run teleop_twist_keyboard teleop_twist_keyboard")
    print("   设置: linear=0.1, angular=0.3")
    
    print("\n4. 建图策略:")
    print("   - 从特征丰富的起点开始")
    print("   - 沿墙壁或障碍物边缘移动") 
    print("   - 每隔一段距离回到已知位置")
    print("   - 最后返回起点形成回环")
    
    print("\n5. 保存优化地图:")
    print("   ros2 launch wheeltec_nav2 save_map.launch.py")

def hardware_check_list():
    """硬件检查清单"""
    print("\n🔧 硬件问题排查清单")
    print("=" * 60)
    
    checks = [
        "✅ 轮子是否有磨损或变形",
        "✅ 轮子气压是否正常（如果是充气轮）",
        "✅ 编码器连接是否牢固",
        "✅ 激光雷达是否水平安装",
        "✅ 激光雷达周围是否有遮挡物",
        "✅ 地面是否有明显打滑",
        "✅ IMU安装是否水平且固定",
        "✅ 电机是否有异响或卡顿"
    ]
    
    for check in checks:
        print(f"  {check}")
    
    print("\n⚠️ 如果硬件有问题，参数调整效果有限！")

def main():
    print("🗺️ 地图偏移问题解决方案")
    print("=" * 70)
    
    analyze_slam_parameters()
    provide_immediate_solutions()
    create_optimized_launch_example()
    hardware_check_list()
    
    print("\n🎯 总结")
    print("=" * 30)
    print("地图偏移通常是多个因素的组合:")
    print("1. 里程计误差 (最重要) - 使用之前的校正系数")
    print("2. 环境特征不足 - 选择合适的建图环境")
    print("3. 运动速度过快 - 降低建图速度")
    print("4. 缺少回环验证 - 形成闭合路径")
    print("\n建议先应用里程计校正，然后在特征丰富的环境重新建图！")

if __name__ == '__main__':
    main()



























