#!/bin/bash

# 双超声波调试启动脚本

echo "=== 双超声波调试模式 ==="

# 编译
echo "编译项目..."
colcon build --packages-select wheeltec_ultrasonic
if [ $? -ne 0 ]; then
    echo "❌ 编译失败"
    exit 1
fi

source install/setup.bash

# 设置调试日志级别
export RCUTILS_LOGGING_SEVERITY_THRESHOLD=DEBUG
export RCUTILS_LOGGING_USE_STDOUT=1

echo "启动调试模式双传感器系统..."
echo "日志级别: DEBUG"
echo "前方传感器: /dev/ttyCH343USB1" 
echo "后方传感器: /dev/ttyCH343USB2"
echo ""
echo "🔍 查看调试信息："
echo "- 查询发送情况"
echo "- 数据接收情况" 
echo "- Modbus解析过程"
echo ""
echo "按 Ctrl+C 停止"
echo ""

# 启动系统
ros2 launch wheeltec_ultrasonic dual_ultrasonic_sensor.launch.py \
    front_serial_port:=/dev/ttyCH343USB1 \
    back_serial_port:=/dev/ttyCH343USB2


