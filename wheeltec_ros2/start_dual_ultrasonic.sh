#!/bin/bash

# 双超声波系统启动脚本 - 自动使用配置的端口

echo "=== 双超声波系统启动 ==="

# 检查配置文件
CONFIG_FILE="$HOME/.wheeltec_ultrasonic_ports.json"

if [ -f "$CONFIG_FILE" ]; then
    echo "✓ 找到端口配置文件"
    
    # 读取配置
    FRONT_PORT=$(python3 -c "
import json
try:
    with open('$CONFIG_FILE', 'r') as f:
        config = json.load(f)
    print(config.get('front', '/dev/ttyUSB0'))
except:
    print('/dev/ttyUSB0')
")
    
    BACK_PORT=$(python3 -c "
import json
try:
    with open('$CONFIG_FILE', 'r') as f:
        config = json.load(f)
    print(config.get('back', '/dev/ttyUSB1'))
except:
    print('/dev/ttyUSB1')
")
    
    echo "配置的端口:"
    echo "  前方传感器: $FRONT_PORT"
    echo "  后方传感器: $BACK_PORT"
    
    # 检查端口是否存在
    if [ ! -e "$FRONT_PORT" ]; then
        echo "❌ 前方传感器端口 $FRONT_PORT 不存在"
        echo "可用的CH343设备:"
        ls -la /dev/ttyCH343USB* 2>/dev/null || echo "  未找到CH343设备"
        exit 1
    fi
    
    if [ ! -e "$BACK_PORT" ]; then
        echo "❌ 后方传感器端口 $BACK_PORT 不存在"
        echo "可用的CH343设备:"
        ls -la /dev/ttyCH343USB* 2>/dev/null || echo "  未找到CH343设备"
        exit 1
    fi
    
    echo "✓ 端口检查通过"
    
else
    echo "❌ 未找到端口配置文件"
    echo "请先运行端口配置:"
    echo "  ./src/wheeltec_ultrasonic/scripts/setup_ultrasonic_ports.sh --setup"
    exit 1
fi

# 编译项目
echo "检查编译状态..."
if [ ! -f "install/wheeltec_ultrasonic/lib/wheeltec_ultrasonic/dual_ultrasonic_sensor_node" ]; then
    echo "编译项目..."
    colcon build --packages-select wheeltec_ultrasonic
    if [ $? -ne 0 ]; then
        echo "❌ 编译失败"
        exit 1
    fi
fi

# 加载环境
source install/setup.bash

echo "启动双超声波传感器系统..."
echo "前方传感器: $FRONT_PORT"
echo "后方传感器: $BACK_PORT"
echo ""
echo "按 Ctrl+C 停止"
echo ""

# 启动系统，明确指定端口
ros2 launch wheeltec_ultrasonic dual_ultrasonic_sensor.launch.py \
    front_serial_port:=$FRONT_PORT \
    back_serial_port:=$BACK_PORT


