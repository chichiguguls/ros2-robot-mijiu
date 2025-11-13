#!/bin/bash

echo "=== 简单运动测试命令 ==="
echo ""
echo "🎮 无需导航系统的测试命令："
echo ""

# 确保环境已加载
source install/setup.bash

echo "📋 测试选项："
echo "  1 - 持续前进测试"
echo "  2 - 持续后退测试"
echo "  3 - 左转测试"
echo "  4 - 右转测试"
echo "  5 - 停止所有运动"
echo "  6 - 交互式控制"
echo ""

read -p "请选择测试选项 (1-6): " choice

case $choice in
    1)
        echo "🚀 开始持续前进测试 (0.2 m/s)"
        echo "按 Ctrl+C 停止"
        ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.2, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}' -r 10
        ;;
    2)
        echo "🔙 开始持续后退测试 (-0.2 m/s)"
        echo "按 Ctrl+C 停止"
        ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: -0.2, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}' -r 10
        ;;
    3)
        echo "↪️ 开始左转测试 (0.5 rad/s)"
        echo "按 Ctrl+C 停止"
        ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.5}}' -r 10
        ;;
    4)
        echo "↩️ 开始右转测试 (-0.5 rad/s)"
        echo "按 Ctrl+C 停止"
        ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: -0.5}}' -r 10
        ;;
    5)
        echo "🛑 发送停止命令"
        ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}' --once
        ;;
    6)
        echo "🎮 启动交互式控制"
        echo "请先确保避障系统已启动，然后在新终端运行:"
        echo "python3 src/wheeltec_ultrasonic/src/simple_move_test.py"
        ;;
    *)
        echo "❌ 无效选择"
        ;;
esac

echo ""
echo "💡 同时观察避障输出:"
echo "ros2 topic echo /cmd_vel_out"


