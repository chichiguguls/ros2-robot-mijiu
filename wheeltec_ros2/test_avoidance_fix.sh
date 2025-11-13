#!/bin/bash

echo "🔧 测试避障修复效果"
echo "==================="

# 编译修复后的代码
echo "1️⃣ 编译修复后的代码..."
colcon build --packages-select wheeltec_ultrasonic
if [ $? -ne 0 ]; then
    echo "❌ 编译失败"
    exit 1
fi

echo "✅ 编译成功"
source install/setup.bash

# 启动避障系统
echo ""
echo "2️⃣ 启动避障系统..."
ros2 launch wheeltec_ultrasonic direction_based_ultrasonic.launch.py &
LAUNCH_PID=$!

# 等待系统启动
echo "⏳ 等待系统初始化..."
sleep 5

# 检查节点状态
echo ""
echo "3️⃣ 检查节点状态..."
if ros2 node list | grep -q "direction_based_avoidance_node"; then
    echo "✅ 避障节点运行中"
else
    echo "❌ 避障节点未启动"
    kill $LAUNCH_PID 2>/dev/null
    exit 1
fi

# 检查传感器数据
echo ""
echo "4️⃣ 检查传感器数据..."
for sensor in front back; do
    echo "  检查${sensor}传感器..."
    if timeout 3 ros2 topic echo /ultrasonic/${sensor} --once >/dev/null 2>&1; then
        echo "    ✅ ${sensor}传感器有数据"
    else
        echo "    ❌ ${sensor}传感器无数据"
    fi
done

# 测试避障响应
echo ""
echo "5️⃣ 测试避障响应..."
echo "  发送前进命令..."

# 发送前进命令并监控输出
ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.2}}' -r 10 &
CMD_PID=$!

echo "  监控避障输出 (5秒)..."
timeout 5 ros2 topic echo /cmd_vel_out

# 停止命令
kill $CMD_PID 2>/dev/null
ros2 topic pub /cmd_vel geometry_msgs/Twist '{}' --once

echo ""
echo "6️⃣ 测试完成"
echo "============"

# 清理
kill $LAUNCH_PID 2>/dev/null
wait $LAUNCH_PID 2>/dev/null

echo ""
echo "💡 如果看到避障输出，说明修复成功！"
echo "💡 如果仍无输出，请运行: python3 fix_avoidance_issue.py"

