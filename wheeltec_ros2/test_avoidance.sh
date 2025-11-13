#!/bin/bash

echo "=== 双超声波避障测试 ==="

# 编译确保最新版本
echo "🔨 编译项目..."
colcon build --packages-select wheeltec_ultrasonic
if [ $? -ne 0 ]; then
    echo "❌ 编译失败"
    exit 1
fi

source install/setup.bash

echo ""
echo "🚀 启动方向式双超声波避障系统"
echo ""
echo "📋 避障测试计划："
echo "   1️⃣ 先观察传感器数据是否正常"
echo "   2️⃣ 测试停止状态（两个传感器都工作）"
echo "   3️⃣ 测试前进避障（前传感器主导）"
echo "   4️⃣ 测试后退避障（后传感器主导）"
echo ""
echo "🎯 智能避障策略："
echo "   - 🚨 紧急距离: <0.30m (停止并转向绕过障碍物)"
echo "   - ⚠️ 警告距离: 0.30-0.50m (减速并开始转向)"
echo "   - 🟢 安全距离: >0.50m (正常速度前进)"
echo "   - 🔄 智能转向: 自动选择左转/右转，每3秒切换偏好"
echo ""
echo "⚡ 测试命令（在另一个终端运行）："
echo ""
echo "# 1. 测试停止状态"
echo "ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.0}}' --once"
echo ""
echo "# 2. 测试前进（观察前传感器避障）"
echo "ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.2}}' --once"
echo ""
echo "# 3. 测试后退（观察后传感器避障）"
echo "ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: -0.2}}' --once"
echo ""
echo "# 4. 测试连续前进（模拟遥控器）"
echo "ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.3}}' -r 10"
echo ""
echo "🔍 观察要点："
echo "   - 传感器激活/停止状态变化"
echo "   - 距离数据实时显示"
echo "   - 智能避障触发（紧急转向/预警转向/正常）"
echo "   - cmd_vel_out 输出：线速度调整 + 角速度避障"
echo "   - 转向方向选择和切换"
echo ""
echo "🚨 注意事项："
echo "   - 准备障碍物（如纸板、书本）"
echo "   - 在传感器前方/后方放置障碍物测试"
echo "   - 观察不同距离的避障反应"
echo ""
echo "按 Ctrl+C 停止测试"
echo ""

# 启动避障系统
ros2 launch wheeltec_ultrasonic direction_based_ultrasonic.launch.py
