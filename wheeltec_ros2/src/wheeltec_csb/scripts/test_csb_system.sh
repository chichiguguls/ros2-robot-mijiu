#!/bin/bash

# CSB超声波避障系统测试脚本

echo "================================================"
echo "  Wheeltec CSB 超声波避障系统 - 测试脚本"
echo "================================================"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 进入工作空间
cd ~/wheeltec_ros2

echo -e "\n${BLUE}[步骤1] 检查串口设备${NC}"
echo "----------------------------------------"
echo "可用的串口设备："
ls -la /dev/ttyUSB* 2>/dev/null
ls -la /dev/ttyCH343USB* 2>/dev/null

# 让用户选择串口
echo -e "\n${YELLOW}请输入E08模组的串口路径（例如: /dev/ttyUSB0）:${NC}"
read -p "串口: " SERIAL_PORT

if [ -z "$SERIAL_PORT" ]; then
    echo -e "${RED}❌ 未指定串口，使用默认 /dev/ttyUSB0${NC}"
    SERIAL_PORT="/dev/ttyUSB0"
fi

# 检查串口是否存在
if [ ! -e "$SERIAL_PORT" ]; then
    echo -e "${RED}❌ 串口 $SERIAL_PORT 不存在！${NC}"
    exit 1
fi

# 检查串口权限
if [ ! -r "$SERIAL_PORT" ] || [ ! -w "$SERIAL_PORT" ]; then
    echo -e "${YELLOW}⚠️  串口权限不足，尝试修改权限...${NC}"
    sudo chmod 666 "$SERIAL_PORT"
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ 权限修改成功${NC}"
    else
        echo -e "${RED}❌ 权限修改失败${NC}"
        exit 1
    fi
fi

echo -e "${GREEN}✅ 串口检查完成: $SERIAL_PORT${NC}"

echo -e "\n${BLUE}[步骤2] 编译CSB包${NC}"
echo "----------------------------------------"
colcon build --packages-select wheeltec_csb
if [ $? -ne 0 ]; then
    echo -e "${RED}❌ 编译失败！${NC}"
    exit 1
fi
echo -e "${GREEN}✅ 编译成功${NC}"

echo -e "\n${BLUE}[步骤3] 加载环境${NC}"
echo "----------------------------------------"
source install/setup.bash
echo -e "${GREEN}✅ 环境加载成功${NC}"

echo -e "\n${BLUE}[步骤4] 选择测试模式${NC}"
echo "----------------------------------------"
echo "1) 只测试传感器（不启动避障）"
echo "2) 测试完整系统（传感器+避障+底盘控制）"
echo "3) 查看传感器数据（实时监控）"
echo "4) 发送测试命令"

read -p "请选择 (1-4): " MODE

case $MODE in
    1)
        echo -e "\n${GREEN}启动传感器节点...${NC}"
        ros2 launch wheeltec_csb csb_ultrasonic.launch.py serial_port:=$SERIAL_PORT
        ;;
    2)
        echo -e "\n${GREEN}启动完整系统（底盘+传感器+避障）...${NC}"
        ros2 launch wheeltec_csb csb_robot_with_avoidance.launch.py serial_port:=$SERIAL_PORT
        ;;
    3)
        echo -e "\n${GREEN}启动传感器数据监控...${NC}"
        echo "在另一个终端启动传感器节点，然后按回车继续..."
        read
        
        echo -e "\n${BLUE}监控传感器数据（按Ctrl+C退出）:${NC}"
        gnome-terminal -- bash -c "ros2 topic echo /ultrasonic/front; exec bash" &
        sleep 0.5
        gnome-terminal -- bash -c "ros2 topic echo /ultrasonic/middle; exec bash" &
        sleep 0.5
        gnome-terminal -- bash -c "ros2 topic echo /ultrasonic/back; exec bash" &
        
        echo -e "${GREEN}已打开3个监控窗口${NC}"
        ;;
    4)
        echo -e "\n${GREEN}发送测试命令...${NC}"
        echo "在另一个终端启动完整系统，然后按回车继续..."
        read
        
        echo -e "\n${BLUE}选择测试命令:${NC}"
        echo "1) 前进 (0.3 m/s)"
        echo "2) 后退 (-0.2 m/s)"
        echo "3) 左转"
        echo "4) 右转"
        echo "5) 停止"
        
        read -p "请选择 (1-5): " CMD
        
        case $CMD in
            1)
                echo -e "${GREEN}发送前进命令...${NC}"
                ros2 topic pub /cmd_vel_raw geometry_msgs/Twist '{linear: {x: 0.3}}' -r 10
                ;;
            2)
                echo -e "${GREEN}发送后退命令...${NC}"
                ros2 topic pub /cmd_vel_raw geometry_msgs/Twist '{linear: {x: -0.2}}' -r 10
                ;;
            3)
                echo -e "${GREEN}发送左转命令...${NC}"
                ros2 topic pub /cmd_vel_raw geometry_msgs/Twist '{angular: {z: 0.5}}' -r 10
                ;;
            4)
                echo -e "${GREEN}发送右转命令...${NC}"
                ros2 topic pub /cmd_vel_raw geometry_msgs/Twist '{angular: {z: -0.5}}' -r 10
                ;;
            5)
                echo -e "${GREEN}发送停止命令...${NC}"
                ros2 topic pub /cmd_vel_raw geometry_msgs/Twist '{linear: {x: 0.0}, angular: {z: 0.0}}' -1
                ;;
            *)
                echo -e "${RED}无效选择${NC}"
                ;;
        esac
        ;;
    *)
        echo -e "${RED}无效选择${NC}"
        exit 1
        ;;
esac

echo -e "\n${GREEN}测试完成！${NC}"


