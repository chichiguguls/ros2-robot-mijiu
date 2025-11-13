#!/bin/bash

echo "🔨 快速编译测试..."
colcon build --packages-select wheeltec_ultrasonic

if [ $? -eq 0 ]; then
    echo "✅ 编译成功！"
    echo ""
    echo "🚀 测试启动..."
    source install/setup.bash
    timeout 10s ros2 launch wheeltec_ultrasonic direction_based_ultrasonic.launch.py
    echo ""
    echo "🔚 测试完成"
else
    echo "❌ 编译失败"
    exit 1
fi


