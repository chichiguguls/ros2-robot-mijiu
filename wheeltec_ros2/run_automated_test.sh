#!/bin/bash

echo "🤖 自动化避障测试脚本"
echo "====================="

# 启动避障系统
echo "🚀 启动避障系统..."
ros2 launch wheeltec_ultrasonic direction_based_ultrasonic.launch.py &
LAUNCH_PID=$!

# 等待系统启动
echo "⏳ 等待系统初始化..."
sleep 5

# 检查系统状态
echo "📊 检查系统状态..."
if ! ros2 node list | grep -q "front_ultrasonic_node"; then
    echo "❌ 前传感器节点未启动"
    kill $LAUNCH_PID 2>/dev/null
    exit 1
fi

if ! ros2 node list | grep -q "back_ultrasonic_node"; then
    echo "❌ 后传感器节点未启动"
    kill $LAUNCH_PID 2>/dev/null
    exit 1
fi

echo "✅ 系统启动正常"

# 测试函数
test_scenario() {
    local scenario=$1
    local cmd=$2
    local duration=$3
    
    echo ""
    echo "🧪 测试场景: $scenario"
    echo "📤 发送命令: $cmd"
    echo "⏱️ 持续时间: ${duration}秒"
    
    # 发送命令
    timeout ${duration} ros2 topic pub /cmd_vel geometry_msgs/Twist "$cmd" -r 10 &
    CMD_PID=$!
    
    # 监控输出
    echo "📊 监控避障输出..."
    timeout ${duration} ros2 topic echo /cmd_vel_out --once
    
    # 停止命令
    kill $CMD_PID 2>/dev/null
    
    # 发送停止命令
    ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.0}, angular: {z: 0.0}}' --once
    
    echo "✅ 场景 $scenario 测试完成"
    sleep 2
}

# 执行测试场景
echo ""
echo "🎯 开始自动化测试序列..."

# 场景1: 前进测试
test_scenario "前进避障" '{linear: {x: 0.3}, angular: {z: 0.0}}' 10

# 场景2: 后退测试  
test_scenario "后退避障" '{linear: {x: -0.3}, angular: {z: 0.0}}' 10

# 场景3: 左转测试
test_scenario "左转测试" '{linear: {x: 0.0}, angular: {z: 0.5}}' 5

# 场景4: 右转测试
test_scenario "右转测试" '{linear: {x: 0.0}, angular: {z: -0.5}}' 5

# 场景5: 复合运动测试
test_scenario "前进+左转" '{linear: {x: 0.2}, angular: {z: 0.3}}' 8

echo ""
echo "📋 测试报告:"
echo "============"
echo "✅ 所有自动化测试场景已完成"
echo "📊 请查看上方输出了解避障行为"
echo "🔍 如需详细分析，请查看系统日志"

# 清理
echo ""
echo "🧹 清理测试环境..."
kill $LAUNCH_PID 2>/dev/null
echo "✅ 自动化测试完成"

