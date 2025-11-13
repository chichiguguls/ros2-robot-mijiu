#!/bin/bash

# CSB快速启动脚本

echo "================================================"
echo "  Wheeltec CSB 超声波避障系统 - 快速启动"
echo "================================================"

# 颜色
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

cd ~/wheeltec_ros2

echo -e "\n${BLUE}[1/4] 编译CSB包...${NC}"
colcon build --packages-select wheeltec_csb --cmake-clean-cache
if [ $? -ne 0 ]; then
    echo -e "${YELLOW}❌ 编译失败！${NC}"
    exit 1
fi

echo -e "\n${GREEN}✅ 编译成功${NC}"

echo -e "\n${BLUE}[2/4] 加载环境...${NC}"
source install/setup.bash
echo -e "${GREEN}✅ 环境加载完成${NC}"

echo -e "\n${BLUE}[3/4] 检查串口...${NC}"
echo "可用串口："
ls -la /dev/ttyUSB* 2>/dev/null
ls -la /dev/ttyCH343USB* 2>/dev/null

echo -e "\n${YELLOW}请输入E08模组串口 (默认: /dev/ttyUSB0):${NC}"
read -p "串口: " SERIAL_PORT
SERIAL_PORT=${SERIAL_PORT:-/dev/ttyUSB0}

# 检查并修改权限
if [ -e "$SERIAL_PORT" ]; then
    if [ ! -r "$SERIAL_PORT" ] || [ ! -w "$SERIAL_PORT" ]; then
        echo -e "${YELLOW}修改串口权限...${NC}"
        sudo chmod 666 "$SERIAL_PORT"
    fi
    echo -e "${GREEN}✅ 串口就绪: $SERIAL_PORT${NC}"
else
    echo -e "${YELLOW}⚠️  警告: 串口 $SERIAL_PORT 不存在${NC}"
fi

echo -e "\n${BLUE}[4/4] 启动系统...${NC}"
echo -e "${GREEN}启动完整系统（底盘控制 + 传感器融合避障）${NC}"
echo ""
echo "📡 话题说明："
echo "  输入: /cmd_vel_raw  (发送速度命令)"
echo "  输出: /cmd_vel      (避障后的命令)"
echo "  数据: /ultrasonic/front, /ultrasonic/middle, /ultrasonic/back"
echo ""
echo "🎮 测试命令 (在新终端)："
echo "  前进: ros2 topic pub /cmd_vel_raw geometry_msgs/Twist '{linear: {x: 0.3}}' -r 10"
echo "  后退: ros2 topic pub /cmd_vel_raw geometry_msgs/Twist '{linear: {x: -0.2}}' -r 10"
echo "  停止: ros2 topic pub /cmd_vel_raw geometry_msgs/Twist '{}' -1"
echo ""
echo "按Ctrl+C退出..."
echo ""

ros2 launch wheeltec_csb csb_robot_with_avoidance.launch.py serial_port:=$SERIAL_PORT


