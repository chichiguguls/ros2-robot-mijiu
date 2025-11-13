#!/bin/bash

echo "=== 避障系统实时监控 ==="
echo ""
echo "🔍 监控以下话题的数据："
echo "   - /ultrasonic/front (前传感器距离)"
echo "   - /ultrasonic/back (后传感器距离)"
echo "   - /ultrasonic/front/active (前传感器状态)"
echo "   - /ultrasonic/back/active (后传感器状态)"
echo "   - /cmd_vel (输入速度命令)"
echo "   - /cmd_vel_out (避障后输出速度)"
echo ""
echo "💡 使用方法："
echo "   1. 在一个终端运行避障系统"
echo "   2. 在另一个终端运行此监控脚本"
echo "   3. 在第三个终端发送速度命令进行测试"
echo ""
echo "按 Ctrl+C 停止监控"
echo ""

# 检查是否有ROS2环境
source install/setup.bash 2>/dev/null || echo "⚠️ 请先运行: source install/setup.bash"

echo "开始监控..."
echo ""

# 使用 ros2 topic echo 监控关键话题
gnome-terminal --tab --title="前传感器距离" -- bash -c "
echo '📡 前传感器距离数据:';
ros2 topic echo /ultrasonic/front --field range;
exec bash
" 2>/dev/null || echo "⚠️ 无法打开新终端窗口"

gnome-terminal --tab --title="后传感器距离" -- bash -c "
echo '📡 后传感器距离数据:';
ros2 topic echo /ultrasonic/back --field range;
exec bash
" 2>/dev/null || echo "⚠️ 无法打开新终端窗口"

gnome-terminal --tab --title="避障输出" -- bash -c "
echo '🎯 避障后输出速度:';
ros2 topic echo /cmd_vel_out;
exec bash
" 2>/dev/null || echo "⚠️ 无法打开新终端窗口"

# 如果无法打开图形终端，使用命令行方式
echo "如果无法看到新窗口，请手动在新终端中运行以下命令："
echo ""
echo "# 监控前传感器："
echo "ros2 topic echo /ultrasonic/front --field range"
echo ""
echo "# 监控后传感器："
echo "ros2 topic echo /ultrasonic/back --field range"
echo ""
echo "# 监控避障输出："
echo "ros2 topic echo /cmd_vel_out"
echo ""
echo "# 监控传感器状态："
echo "ros2 topic echo /ultrasonic/front/active"
echo "ros2 topic echo /ultrasonic/back/active"


