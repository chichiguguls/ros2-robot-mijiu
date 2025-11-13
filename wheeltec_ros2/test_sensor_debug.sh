#!/bin/bash

echo "=== 传感器调试测试 ==="

# 编译
colcon build --packages-select wheeltec_ultrasonic
if [ $? -ne 0 ]; then
    echo "❌ 编译失败"
    exit 1
fi

source install/setup.bash

echo ""
echo "🚀 启动调试版本系统"
echo "📊 现在会显示详细的："
echo "   - 📤 Modbus查询发送"
echo "   - 📥 数据接收情况"
echo "   - 🔍 缓冲区解析过程"
echo "   - ✅ 成功的Modbus响应"
echo ""
echo "🎮 测试命令 (在另一个终端运行)："
echo "   # 停止状态 (两个传感器都应该工作)"
echo "   ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.0}}' --once"
echo ""
echo "   # 前进状态 (前传感器工作)"
echo "   ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.2}}' --once"
echo ""
echo "   # 后退状态 (后传感器工作)"
echo "   ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: -0.2}}' --once"
echo ""
echo "按 Ctrl+C 停止"
echo ""

# 启动系统
ros2 launch wheeltec_ultrasonic direction_based_ultrasonic.launch.py


