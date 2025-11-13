#!/bin/bash

# 方向式超声波传感器测试脚本

echo "=== 方向式超声波传感器测试 ==="

# 编译
echo "🔨 编译项目..."
colcon build --packages-select wheeltec_ultrasonic
if [ $? -ne 0 ]; then
    echo "❌ 编译失败"
    exit 1
fi

source install/setup.bash

echo ""
echo "🚀 启动方向式超声波系统（含距离监控）"
echo ""
echo "📝 测试计划："
echo "   1. 启动后两个传感器都会激活并显示距离"
echo "   2. 发送前进命令测试前传感器"
echo "   3. 发送后退命令测试后传感器"
echo "   4. 停止时两个传感器都工作进行监控"
echo ""
echo "🎯 观察要点："
echo "   - 🟢 距离 > 1.0m (正常)"
echo "   - 🟡 距离 0.5-1.0m (警告)"  
echo "   - 🔴 距离 < 0.5m (危险)"
echo "   - 🔄 传感器状态变化"
echo ""
echo "⚡ 同时运行测试命令："
echo "   ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.2}}' --once"
echo "   ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: -0.2}}' --once"
echo "   ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.0}}' --once"
echo ""
echo "按 Ctrl+C 停止测试"
echo ""

# 启动系统
ros2 launch wheeltec_ultrasonic direction_based_ultrasonic.launch.py


