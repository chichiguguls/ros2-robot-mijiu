#!/bin/bash
# 一拖四超声波雷达快速测试脚本

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}   一拖四超声波雷达系统 - 快速测试       ${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# 检查串口设备
echo -e "${YELLOW}[1/5] 检查串口设备...${NC}"
if [ -e "/dev/ultrasonic" ]; then
    echo -e "${GREEN}✅ /dev/ultrasonic 存在${NC}"
    ls -la /dev/ultrasonic
else
    echo -e "${RED}❌ /dev/ultrasonic 不存在${NC}"
    echo -e "${YELLOW}可用的串口设备:${NC}"
    ls -la /dev/ttyUSB* 2>/dev/null || echo "没有找到 ttyUSB*"
    ls -la /dev/ttyCH343USB* 2>/dev/null || echo "没有找到 ttyCH343USB*"
    echo ""
    echo -e "${YELLOW}提示: 请手动指定串口，例如:${NC}"
    echo "  ros2 launch wheeltec_csb csb_ultrasonic.launch.py serial_port:=/dev/ttyUSB0"
    exit 1
fi

echo ""

# 检查串口权限
echo -e "${YELLOW}[2/5] 检查串口权限...${NC}"
if [ -r "/dev/ultrasonic" ] && [ -w "/dev/ultrasonic" ]; then
    echo -e "${GREEN}✅ 串口权限正常${NC}"
else
    echo -e "${RED}❌ 串口权限不足${NC}"
    echo -e "${YELLOW}请运行: sudo chmod 666 /dev/ultrasonic${NC}"
    echo -e "${YELLOW}或添加用户组: sudo usermod -a -G dialout \$USER${NC}"
    exit 1
fi

echo ""

# 检查ROS2环境
echo -e "${YELLOW}[3/5] 检查ROS2环境...${NC}"
if [ -z "$ROS_DISTRO" ]; then
    echo -e "${RED}❌ ROS2环境未source${NC}"
    echo -e "${YELLOW}请运行: source ~/wheeltec_ros2/install/setup.bash${NC}"
    exit 1
else
    echo -e "${GREEN}✅ ROS2环境正常 (ROS_DISTRO=$ROS_DISTRO)${NC}"
fi

echo ""

# 检查wheeltec_csb包
echo -e "${YELLOW}[4/5] 检查wheeltec_csb包...${NC}"
if ros2 pkg list | grep -q "wheeltec_csb"; then
    echo -e "${GREEN}✅ wheeltec_csb包已安装${NC}"
else
    echo -e "${RED}❌ wheeltec_csb包未找到${NC}"
    echo -e "${YELLOW}请编译: colcon build --packages-select wheeltec_csb${NC}"
    exit 1
fi

echo ""

# 菜单选择
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${YELLOW}[5/5] 请选择测试项目:${NC}"
echo ""
echo "  1) 仅启动超声波雷达（测试传感器）"
echo "  2) 启动完整系统（底盘+超声波避障）"
echo "  3) 查看雷达实时数据"
echo "  4) 发送前进测试命令"
echo "  5) 发送后退测试命令"
echo "  6) 诊断E08硬件"
echo "  0) 退出"
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

read -p "请输入选项 [0-6]: " choice

case $choice in
    1)
        echo -e "${GREEN}启动超声波雷达...${NC}"
        echo ""
        echo -e "${YELLOW}提示: 按Ctrl+C停止${NC}"
        sleep 2
        ros2 launch wheeltec_csb csb_ultrasonic.launch.py
        ;;
    2)
        echo -e "${GREEN}启动完整系统（底盘+超声波避障）...${NC}"
        echo ""
        echo -e "${YELLOW}提示: 按Ctrl+C停止${NC}"
        sleep 2
        ros2 launch wheeltec_csb csb_robot_with_avoidance.launch.py
        ;;
    3)
        echo -e "${GREEN}查看雷达实时数据...${NC}"
        echo ""
        echo -e "${YELLOW}选择要查看的传感器:${NC}"
        echo "  1) 前方雷达"
        echo "  2) 中部雷达"
        echo "  3) 后方雷达"
        echo "  4) 全部（分别显示）"
        read -p "请选择 [1-4]: " sensor_choice
        
        case $sensor_choice in
            1)
                echo -e "${GREEN}查看前方雷达数据...${NC}"
                ros2 topic echo /ultrasonic/front
                ;;
            2)
                echo -e "${GREEN}查看中部雷达数据...${NC}"
                ros2 topic echo /ultrasonic/middle
                ;;
            3)
                echo -e "${GREEN}查看后方雷达数据...${NC}"
                ros2 topic echo /ultrasonic/back
                ;;
            4)
                echo -e "${GREEN}查看全部雷达频率...${NC}"
                echo ""
                echo "前方雷达:"
                timeout 5 ros2 topic hz /ultrasonic/front 2>/dev/null || echo "  无数据"
                echo ""
                echo "中部雷达:"
                timeout 5 ros2 topic hz /ultrasonic/middle 2>/dev/null || echo "  无数据"
                echo ""
                echo "后方雷达:"
                timeout 5 ros2 topic hz /ultrasonic/back 2>/dev/null || echo "  无数据"
                ;;
        esac
        ;;
    4)
        echo -e "${GREEN}发送前进测试命令 (0.3 m/s)...${NC}"
        echo ""
        echo -e "${YELLOW}提示: 按Ctrl+C停止${NC}"
        echo -e "${YELLOW}注意: 确保雷达系统已启动！${NC}"
        sleep 3
        ros2 topic pub /cmd_vel_raw geometry_msgs/Twist '{linear: {x: 0.3, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}' -r 10
        ;;
    5)
        echo -e "${GREEN}发送后退测试命令 (-0.2 m/s)...${NC}"
        echo ""
        echo -e "${YELLOW}提示: 按Ctrl+C停止${NC}"
        echo -e "${YELLOW}注意: 确保雷达系统已启动！${NC}"
        sleep 3
        ros2 topic pub /cmd_vel_raw geometry_msgs/Twist '{linear: {x: -0.2, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}' -r 10
        ;;
    6)
        echo -e "${GREEN}诊断E08硬件...${NC}"
        echo ""
        if [ -f "src/wheeltec_csb/scripts/diagnose_e08.py" ]; then
            python3 src/wheeltec_csb/scripts/diagnose_e08.py
        else
            echo -e "${RED}❌ 诊断脚本不存在${NC}"
            echo -e "${YELLOW}请确保在工作空间根目录运行此脚本${NC}"
        fi
        ;;
    0)
        echo -e "${GREEN}退出${NC}"
        exit 0
        ;;
    *)
        echo -e "${RED}无效选项${NC}"
        exit 1
        ;;
esac

echo ""
echo -e "${GREEN}测试完成！${NC}"

