#!/bin/bash
# CSB超声波避障系统实时监控脚本

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m' # No Color

# 图标
ICON_FRONT="🔵"
ICON_BACK="🔴"
ICON_WARN="⚠️ "
ICON_OK="✅"
ICON_ERROR="❌"

clear

echo -e "${CYAN}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║      Wheeltec CSB 超声波避障系统 - 实时监控面板        ║${NC}"
echo -e "${CYAN}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

# 检查节点是否运行
check_node() {
    if ros2 node list | grep -q "$1"; then
        echo -e "${ICON_OK} ${GREEN}$2 运行中${NC}"
        return 0
    else
        echo -e "${ICON_ERROR} ${RED}$2 未运行${NC}"
        return 1
    fi
}

# 获取传感器数据
get_sensor_data() {
    timeout 1 ros2 topic echo $1 --field range --once 2>/dev/null
}

# 获取障碍状态
get_obstacle_status() {
    timeout 1 ros2 topic echo /obstacle_detected --field data --once 2>/dev/null
}

# 距离颜色
distance_color() {
    local dist=$1
    if (( $(echo "$dist < 0.25" | bc -l) )); then
        echo -e "${RED}$dist${NC}"
    elif (( $(echo "$dist < 0.40" | bc -l) )); then
        echo -e "${MAGENTA}$dist${NC}"
    elif (( $(echo "$dist < 0.80" | bc -l) )); then
        echo -e "${YELLOW}$dist${NC}"
    else
        echo -e "${GREEN}$dist${NC}"
    fi
}

# 距离条
distance_bar() {
    local dist=$1
    local max=4.0
    local width=30
    local filled=$(echo "$dist / $max * $width" | bc | cut -d'.' -f1)
    
    printf "["
    for ((i=0; i<$filled; i++)); do
        printf "█"
    done
    for ((i=$filled; i<$width; i++)); do
        printf "░"
    done
    printf "]"
}

echo "【节点状态】"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
check_node "e08_ultrasonic_node" "E08 传感器节点"
check_node "csb_avoidance_node" "CSB 避障节点"
echo ""

echo "【实时传感器数据】（每秒刷新，Ctrl+C 退出）"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

while true; do
    # 移动光标到固定位置
    tput cup 12 0
    
    # 获取数据
    front_dist=$(get_sensor_data "/ultrasonic/front")
    back_dist=$(get_sensor_data "/ultrasonic/back")
    obstacle=$(get_obstacle_status)
    
    # 显示数据
    if [ -n "$front_dist" ]; then
        front_colored=$(distance_color "$front_dist")
        front_bar=$(distance_bar "$front_dist")
        echo -e "${ICON_FRONT} 前方传感器: ${front_colored} m  ${front_bar}"
    else
        echo -e "${ICON_FRONT} 前方传感器: ${RED}无数据${NC}"
    fi
    
    if [ -n "$back_dist" ]; then
        back_colored=$(distance_color "$back_dist")
        back_bar=$(distance_bar "$back_dist")
        echo -e "${ICON_BACK} 后方传感器: ${back_colored} m  ${back_bar}"
    else
        echo -e "${ICON_BACK} 后方传感器: ${RED}无数据${NC}"
    fi
    
    echo ""
    
    # 障碍物状态
    if [ "$obstacle" = "true" ]; then
        echo -e "${ICON_WARN} ${RED}检测到障碍物！${NC}"
    elif [ "$obstacle" = "false" ]; then
        echo -e "${ICON_OK} ${GREEN}无障碍物，可以通行${NC}"
    else
        echo -e "   障碍检测: ${YELLOW}未知${NC}"
    fi
    
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    
    # 距离说明
    echo ""
    echo "距离阈值说明："
    echo -e "  ${GREEN}█${NC} > 0.80m  正常通过"
    echo -e "  ${YELLOW}█${NC} 0.40-0.80m  警告减速"
    echo -e "  ${MAGENTA}█${NC} 0.25-0.40m  安全停止"
    echo -e "  ${RED}█${NC} < 0.25m  紧急停止"
    
    # 时间戳
    echo ""
    echo -e "${BLUE}更新时间: $(date '+%Y-%m-%d %H:%M:%S')${NC}"
    
    sleep 1
done


