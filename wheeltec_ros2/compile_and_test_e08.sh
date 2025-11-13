#!/bin/bash

echo "=========================================="
echo "E08 修复编译和测试"
echo "=========================================="
echo ""
echo "✅ 关键修复: 触发指令改为 FF FF 00 (3字节)"
echo "   (从Windows日志确认: TX: FF FF 00)"
echo ""
echo "=========================================="
echo ""

cd ~/wheeltec_ros2

# 清除旧的编译文件
echo "步骤1: 清除旧编译文件..."
rm -rf build/wheeltec_csb install/wheeltec_csb
echo "✅ 清除完成"
echo ""

# 编译
echo "步骤2: 编译代码..."
colcon build --packages-select wheeltec_csb

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ 编译失败!"
    exit 1
fi

echo ""
echo "✅ 编译成功!"
echo ""

# Source
source install/setup.bash

echo "=========================================="
echo "步骤3: 启动E08节点"
echo "=========================================="
echo ""
echo "预期结果:"
echo "  ✅ 应该能看到正常的距离数据 (不再是0xFFFD)"
echo "  ✅ 接口1: 约0.2-0.3m"
echo "  ✅ 接口3: 约0.4-0.5m"
echo ""
echo "按 Ctrl+C 停止"
echo ""
echo "=========================================="
echo ""

ros2 launch wheeltec_csb csb_ultrasonic.launch.py


