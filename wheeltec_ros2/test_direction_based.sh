#!/bin/bash

# 方向式双超声波测试脚本

echo "=== 方向式双超声波测试 ==="

# 编译项目
echo "🔨 编译项目..."
colcon build --packages-select wheeltec_ultrasonic
if [ $? -ne 0 ]; then
    echo "❌ 编译失败"
    exit 1
fi

source install/setup.bash

echo ""
echo "🚀 启动方向式双超声波系统"
echo "📡 前方传感器: /dev/ttyCH343USB1 (前进时工作)"
echo "📡 后方传感器: /dev/ttyCH343USB2 (后退时工作)"
echo ""
echo "💡 测试说明："
echo "   - 发送前进命令 (linear.x > 0) 时，前传感器激活"
echo "   - 发送后退命令 (linear.x < 0) 时，后传感器激活"
echo "   - 停止或转向时，传感器自动停止"
echo "   - 每个传感器独立工作，避免冲突"
echo ""
echo "🔍 观察日志："
echo "   - 传感器激活/停止状态"
echo "   - 距离数据读取"  
echo "   - 避障逻辑执行"
echo ""
echo "按 Ctrl+C 停止测试"
echo ""

# 启动系统
ros2 launch wheeltec_ultrasonic direction_based_ultrasonic.launch.py


