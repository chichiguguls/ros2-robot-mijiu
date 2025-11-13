#!/bin/bash

# E08 新配置测试脚本
# 根据Windows配置软件的设置修改后的测试

echo "=========================================="
echo "E08 受控输出模式测试"
echo "=========================================="
echo ""
echo "配置信息:"
echo "  - 触发指令: 0xFF (单字节)"
echo "  - 触发周期: 500ms"
echo "  - 数据起始位置: 2"
echo "  - 数据个数: 4"
echo "  - 数据位: 16位, 高位在前"
echo "  - 帧格式: FF + 地址 + 8字节数据 + 校验和 = 11字节"
echo ""
echo "=========================================="
echo ""

# 检查串口
if [ ! -e "/dev/ultrasonic" ]; then
    echo "❌ 错误: /dev/ultrasonic 不存在"
    echo ""
    echo "可用串口:"
    ls -la /dev/ttyUSB* /dev/ttyCH343USB* 2>/dev/null || echo "  未找到串口设备"
    echo ""
    echo "请先设置udev规则或创建符号链接"
    exit 1
fi

echo "✅ 串口设备: /dev/ultrasonic"
ls -la /dev/ultrasonic
echo ""

# 检查权限
if [ ! -r "/dev/ultrasonic" ] || [ ! -w "/dev/ultrasonic" ]; then
    echo "⚠️  权限不足，尝试修改权限..."
    sudo chmod 666 /dev/ultrasonic
    echo "✅ 权限已修改"
    echo ""
fi

# 编译
echo "=========================================="
echo "步骤1: 编译代码"
echo "=========================================="
cd ~/wheeltec_ros2
colcon build --packages-select wheeltec_csb
if [ $? -ne 0 ]; then
    echo "❌ 编译失败!"
    exit 1
fi
echo "✅ 编译成功"
echo ""

# Source
source install/setup.bash

# 启动节点
echo "=========================================="
echo "步骤2: 启动E08节点"
echo "=========================================="
echo ""
echo "⚠️  注意观察日志中的以下信息:"
echo "  1. '✅ 发送触发指令: FF' - 确认触发指令发送"
echo "  2. '收到数据帧: FF XX XX ...' - 查看接收到的数据"
echo "  3. 接口1和接口3的距离值"
echo "  4. 是否有0xFFFD异常警告"
echo ""
echo "如果仍然显示0xFFFD异常，说明是硬件问题:"
echo "  - 检查DYP-A21传感器供电(5V)"
echo "  - 检查TX/RX接线"
echo "  - 尝试在Windows软件中测试"
echo ""
echo "按 Ctrl+C 停止测试"
echo ""
echo "=========================================="
echo "启动中..."
echo "=========================================="
echo ""

ros2 launch wheeltec_csb csb_ultrasonic.launch.py

echo ""
echo "测试结束"

