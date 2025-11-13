#!/bin/bash

echo "=== 自动化避障测试脚本 ==="

# 检查ROS2环境
source install/setup.bash

echo ""
echo "🤖 开始自动化避障测试..."
echo "⚠️ 请确保避障系统已经启动！"
echo ""

# 等待用户确认
read -p "按回车键开始测试，或 Ctrl+C 取消..."

echo ""
echo "📋 测试序列："
echo ""

# 测试1：停止状态
echo "🔵 测试1: 停止状态（两传感器都应激活）"
ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.0}, angular: {z: 0.0}}' --once
echo "   发送停止命令，观察5秒..."
sleep 5

echo ""
echo "🔵 测试2: 慢速前进（前传感器主导避障）"
ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.1}, angular: {z: 0.0}}' --once
echo "   发送慢速前进命令，观察5秒..."
echo "   请在前方放置障碍物测试避障..."
sleep 5

echo ""
echo "🔵 测试3: 正常前进（测试警告和安全距离）"
ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.3}, angular: {z: 0.0}}' --once
echo "   发送正常前进命令，观察5秒..."
echo "   移动前方障碍物，观察避障反应..."
sleep 5

echo ""
echo "🔵 测试4: 慢速后退（后传感器主导避障）"
ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: -0.1}, angular: {z: 0.0}}' --once
echo "   发送慢速后退命令，观察5秒..."
echo "   请在后方放置障碍物测试避障..."
sleep 5

echo ""
echo "🔵 测试5: 正常后退（测试后方避障）"
ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: -0.3}, angular: {z: 0.0}}' --once
echo "   发送正常后退命令，观察5秒..."
echo "   移动后方障碍物，观察避障反应..."
sleep 5

echo ""
echo "🔵 测试6: 转向测试（两传感器都应激活）"
ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.0}, angular: {z: 0.5}}' --once
echo "   发送转向命令，观察5秒..."
sleep 5

echo ""
echo "🔵 测试7: 连续前进测试（持续10秒）"
echo "   开始连续前进，请实时移动障碍物测试动态避障..."
timeout 10s ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.2}, angular: {z: 0.0}}' -r 5

echo ""
echo "🔵 最终停止"
ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.0}, angular: {z: 0.0}}' --once

echo ""
echo "✅ 自动化测试完成！"
echo ""
echo "📊 测试总结："
echo "   - 检查是否所有传感器都正常激活/停止"
echo "   - 确认避障逻辑是否按预期工作"
echo "   - 验证前进/后退时对应传感器是否主导避障"
echo "   - 观察停止/转向时是否两传感器都工作"
echo ""
echo "🔧 如发现问题，请检查："
echo "   - 传感器数据是否正常"
echo "   - 避障参数是否合适"
echo "   - 传感器激活逻辑是否正确"


