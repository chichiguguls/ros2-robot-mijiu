#!/bin/bash
# CSB融合避障快速测试脚本

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}   CSB融合避障系统 - 快速测试工具        ${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# 检查系统状态
echo -e "${YELLOW}[1/3] 检查系统状态...${NC}"

# 检查节点
if ! ros2 node list 2>/dev/null | grep -q "csb_avoidance_node"; then
    echo -e "${RED}❌ 避障节点未运行${NC}"
    echo -e "${YELLOW}请先启动: ros2 launch wheeltec_csb csb_robot_with_avoidance.launch.py${NC}"
    exit 1
fi
echo -e "${GREEN}✅ 避障节点运行中${NC}"

# 检查传感器
TOPICS=$(ros2 topic list 2>/dev/null | grep ultrasonic | wc -l)
if [ "$TOPICS" -lt 3 ]; then
    echo -e "${RED}❌ 传感器话题不足 (需要3个，找到${TOPICS}个)${NC}"
    exit 1
fi
echo -e "${GREEN}✅ 传感器话题正常 (${TOPICS}个)${NC}"

echo ""

# 选择测试场景
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${YELLOW}[2/3] 请选择测试场景:${NC}"
echo ""
echo "  1) 前进避障测试 (速度: 0.3 m/s)"
echo "  2) 后退避障测试 (速度: -0.2 m/s)"
echo "  3) 慢速前进测试 (速度: 0.15 m/s)"
echo "  4) 左转测试 (角速度: 0.5 rad/s)"
echo "  5) 右转测试 (角速度: -0.5 rad/s)"
echo "  6) 实时监控 (查看所有数据)"
echo "  7) 停止所有运动"
echo "  0) 退出"
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

read -p "请输入选项 [0-7]: " choice

case $choice in
    1)
        echo -e "${GREEN}[3/3] 启动前进避障测试...${NC}"
        echo ""
        echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo -e "${CYAN}测试说明:${NC}"
        echo "  - 机器人将以 0.3 m/s 前进"
        echo "  - 在前方放置障碍物观察避障行为"
        echo "  - 预期行为:"
        echo "    > 0.80m: 正常前进"
        echo "    0.40-0.80m: 减速 + 轻微转向"
        echo "    0.25-0.40m: 停止 + 转向避障"
        echo "    < 0.25m: 紧急停止 + 快速转向"
        echo ""
        echo -e "${YELLOW}按 Ctrl+C 停止测试${NC}"
        echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        sleep 2
        
        ros2 topic pub /cmd_vel_raw geometry_msgs/Twist \
          '{linear: {x: 0.3, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}' -r 10
        ;;
        
    2)
        echo -e "${GREEN}[3/3] 启动后退避障测试...${NC}"
        echo ""
        echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo -e "${CYAN}测试说明:${NC}"
        echo "  - 机器人将以 -0.2 m/s 后退"
        echo "  - 在后方放置障碍物观察避障行为"
        echo "  - 注意: 前方障碍物不应影响后退"
        echo ""
        echo -e "${YELLOW}按 Ctrl+C 停止测试${NC}"
        echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        sleep 2
        
        ros2 topic pub /cmd_vel_raw geometry_msgs/Twist \
          '{linear: {x: -0.2, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}' -r 10
        ;;
        
    3)
        echo -e "${GREEN}[3/3] 启动慢速前进测试...${NC}"
        echo ""
        echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo -e "${CYAN}测试说明:${NC}"
        echo "  - 机器人将以 0.15 m/s 慢速前进"
        echo "  - 适合狭窄空间或精确避障测试"
        echo ""
        echo -e "${YELLOW}按 Ctrl+C 停止测试${NC}"
        echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        sleep 2
        
        ros2 topic pub /cmd_vel_raw geometry_msgs/Twist \
          '{linear: {x: 0.15, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}' -r 10
        ;;
        
    4)
        echo -e "${GREEN}[3/3] 启动左转测试...${NC}"
        echo ""
        echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo -e "${CYAN}测试说明:${NC}"
        echo "  - 机器人将原地左转"
        echo "  - 任何方向的障碍物都应触发避障"
        echo ""
        echo -e "${YELLOW}按 Ctrl+C 停止测试${NC}"
        echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        sleep 2
        
        ros2 topic pub /cmd_vel_raw geometry_msgs/Twist \
          '{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.5}}' -r 10
        ;;
        
    5)
        echo -e "${GREEN}[3/3] 启动右转测试...${NC}"
        echo ""
        echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo -e "${CYAN}测试说明:${NC}"
        echo "  - 机器人将原地右转"
        echo "  - 任何方向的障碍物都应触发避障"
        echo ""
        echo -e "${YELLOW}按 Ctrl+C 停止测试${NC}"
        echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        sleep 2
        
        ros2 topic pub /cmd_vel_raw geometry_msgs/Twist \
          '{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: -0.5}}' -r 10
        ;;
        
    6)
        echo -e "${GREEN}[3/3] 启动实时监控...${NC}"
        echo ""
        echo -e "${YELLOW}按 Ctrl+C 退出监控${NC}"
        sleep 2
        
        while true; do
            clear
            echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
            echo -e "${BLUE}  CSB融合避障系统 - 实时监控            ${NC}"
            echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
            echo ""
            
            # 传感器数据
            echo -e "${CYAN}📡 传感器距离:${NC}"
            FRONT=$(timeout 0.2 ros2 topic echo /ultrasonic/front --once 2>/dev/null | grep 'range:' | awk '{print $2}')
            MIDDLE=$(timeout 0.2 ros2 topic echo /ultrasonic/middle --once 2>/dev/null | grep 'range:' | awk '{print $2}')
            BACK=$(timeout 0.2 ros2 topic echo /ultrasonic/back --once 2>/dev/null | grep 'range:' | awk '{print $2}')
            
            # 颜色显示距离（根据阈值）
            if (( $(echo "$FRONT < 0.4" | bc -l 2>/dev/null || echo 0) )); then
                echo -e "  ${RED}🔴 前方: ${FRONT:-0.000} m (危险)${NC}"
            elif (( $(echo "$FRONT < 0.8" | bc -l 2>/dev/null || echo 0) )); then
                echo -e "  ${YELLOW}🟡 前方: ${FRONT:-0.000} m (警告)${NC}"
            else
                echo -e "  ${GREEN}🟢 前方: ${FRONT:-0.000} m (安全)${NC}"
            fi
            
            if (( $(echo "$MIDDLE < 0.4" | bc -l 2>/dev/null || echo 0) )); then
                echo -e "  ${RED}🔴 中部: ${MIDDLE:-0.000} m (危险)${NC}"
            elif (( $(echo "$MIDDLE < 0.8" | bc -l 2>/dev/null || echo 0) )); then
                echo -e "  ${YELLOW}🟡 中部: ${MIDDLE:-0.000} m (警告)${NC}"
            else
                echo -e "  ${GREEN}🟢 中部: ${MIDDLE:-0.000} m (安全)${NC}"
            fi
            
            if (( $(echo "$BACK < 0.4" | bc -l 2>/dev/null || echo 0) )); then
                echo -e "  ${RED}🔴 后方: ${BACK:-0.000} m (危险)${NC}"
            elif (( $(echo "$BACK < 0.8" | bc -l 2>/dev/null || echo 0) )); then
                echo -e "  ${YELLOW}🟡 后方: ${BACK:-0.000} m (警告)${NC}"
            else
                echo -e "  ${GREEN}🟢 后方: ${BACK:-0.000} m (安全)${NC}"
            fi
            
            echo ""
            echo -e "${CYAN}🎮 输入命令 (/cmd_vel_raw):${NC}"
            CMD_RAW=$(timeout 0.2 ros2 topic echo /cmd_vel_raw --once 2>/dev/null)
            LINEAR_IN=$(echo "$CMD_RAW" | grep -A 3 "linear:" | grep "x:" | awk '{print $2}')
            ANGULAR_IN=$(echo "$CMD_RAW" | grep -A 3 "angular:" | grep "z:" | awk '{print $2}')
            printf "  线速度: %.3f m/s\n" ${LINEAR_IN:-0}
            printf "  角速度: %.3f rad/s\n" ${ANGULAR_IN:-0}
            
            echo ""
            echo -e "${CYAN}📤 避障输出 (/cmd_vel):${NC}"
            CMD_OUT=$(timeout 0.2 ros2 topic echo /cmd_vel --once 2>/dev/null)
            LINEAR_OUT=$(echo "$CMD_OUT" | grep -A 3 "linear:" | grep "x:" | awk '{print $2}')
            ANGULAR_OUT=$(echo "$CMD_OUT" | grep -A 3 "angular:" | grep "z:" | awk '{print $2}')
            printf "  线速度: %.3f m/s\n" ${LINEAR_OUT:-0}
            printf "  角速度: %.3f rad/s\n" ${ANGULAR_OUT:-0}
            
            # 显示状态
            echo ""
            if [ "$(echo "$LINEAR_IN == 0 && $ANGULAR_IN == 0" | bc -l 2>/dev/null || echo 0)" -eq 1 ]; then
                echo -e "${CYAN}状态: ${NC}待机"
            elif [ "$(echo "$LINEAR_OUT == 0 && $ANGULAR_OUT == 0 && $LINEAR_IN != 0" | bc -l 2>/dev/null || echo 0)" -eq 1 ]; then
                echo -e "${RED}状态: 🛑 避障中 (已停止)${NC}"
            elif [ "$(echo "$LINEAR_OUT != $LINEAR_IN" | bc -l 2>/dev/null || echo 0)" -eq 1 ]; then
                echo -e "${YELLOW}状态: ⚠️  避障中 (减速)${NC}"
            else
                echo -e "${GREEN}状态: ✅ 正常运行${NC}"
            fi
            
            echo ""
            echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
            echo -e "${YELLOW}按 Ctrl+C 退出${NC}"
            
            sleep 0.3
        done
        ;;
        
    7)
        echo -e "${GREEN}[3/3] 停止所有运动...${NC}"
        ros2 topic pub /cmd_vel_raw geometry_msgs/Twist \
          '{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}' -1
        echo -e "${GREEN}✅ 已发送停止命令${NC}"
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

