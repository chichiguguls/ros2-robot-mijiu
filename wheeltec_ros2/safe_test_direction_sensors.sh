#!/bin/bash

# 安全测试方向式超声波传感器

echo "=== 安全测试方向式超声波传感器 ==="

# 编译
echo "🔨 编译项目..."
colcon build --packages-select wheeltec_ultrasonic
if [ $? -ne 0 ]; then
    echo "❌ 编译失败"
    exit 1
fi

source install/setup.bash

echo ""
echo "🔍 检查串口设备..."
ls -la /dev/ttyCH343USB* 2>/dev/null || echo "❌ 未找到CH343设备"

echo ""
echo "🚀 启动方向式超声波系统（安全模式）"
echo ""
echo "📋 修复内容："
echo "   - 延迟激活传感器（避免初始化崩溃）"
echo "   - 增强异常处理"
echo "   - 安全的串口初始化"
echo ""
echo "🎯 预期看到："
echo "   - 节点启动日志"
echo "   - 500ms后传感器激活"
echo "   - 🟢🟡🔴 距离数据显示"
echo ""
echo "❗ 如果还是崩溃，请检查："
echo "   - 串口权限: sudo chmod 666 /dev/ttyCH343USB*"
echo "   - 串口被占用: sudo lsof /dev/ttyCH343USB*"
echo ""
echo "按 Ctrl+C 停止测试"
echo ""

# 启动系统，监控进程状态
timeout 30s ros2 launch wheeltec_ultrasonic direction_based_ultrasonic.launch.py

echo ""
echo "🔚 测试完成或超时"


