#!/bin/bash
# 超声波实时监控脚本
# 用于验证超声波传感器是否正常工作

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

echo -e "${CYAN}超声波实时监控${NC}"
echo "按 Ctrl+C 停止"
echo ""

while true; do
    clear
    echo -e "${CYAN}══════════════════════════════════════${NC}"
    echo -e "${CYAN}   超声波传感器实时数据监控          ${NC}"
    echo -e "${CYAN}══════════════════════════════════════${NC}"
    echo ""
    
    # 获取数据
    front=$(timeout 0.5 ros2 topic echo /ultrasonic/front --field range --once 2>/dev/null | tr -d '\n')
    middle=$(timeout 0.5 ros2 topic echo /ultrasonic/middle --field range --once 2>/dev/null | tr -d '\n')
    back=$(timeout 0.5 ros2 topic echo /ultrasonic/back --field range --once 2>/dev/null | tr -d '\n')
    
    # 显示数据（带颜色）
    if [ -n "$front" ]; then
        if (( $(echo "$front < 0.5" | bc -l 2>/dev/null) )); then
            echo -e "🔴 前部传感器: ${RED}${front} m${NC} (近距离！)"
        else
            echo -e "🟢 前部传感器: ${GREEN}${front} m${NC}"
        fi
    else
        echo -e "⚫ 前部传感器: ${YELLOW}N/A${NC}"
    fi
    
    if [ -n "$middle" ]; then
        if (( $(echo "$middle < 0.5" | bc -l 2>/dev/null) )); then
            echo -e "🔴 中部传感器: ${RED}${middle} m${NC} (近距离！)"
        else
            echo -e "🟢 中部传感器: ${GREEN}${middle} m${NC}"
        fi
    else
        echo -e "⚫ 中部传感器: ${YELLOW}N/A${NC}"
    fi
    
    if [ -n "$back" ]; then
        if (( $(echo "$back < 0.5" | bc -l 2>/dev/null) )); then
            echo -e "🔴 后部传感器: ${RED}${back} m${NC} (近距离！)"
        else
            echo -e "🟢 后部传感器: ${GREEN}${back} m${NC}"
        fi
    else
        echo -e "⚫ 后部传感器: ${YELLOW}N/A${NC}"
    fi
    
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    
    # 检查虚拟LaserScan
    scan_hz=$(timeout 1 ros2 topic hz /ultrasonic_scan 2>/dev/null | grep -oP '(?<=average rate: )[0-9.]+' | head -1)
    if [ -n "$scan_hz" ]; then
        echo -e "📡 虚拟LaserScan: ${GREEN}${scan_hz} Hz${NC}"
    else
        echo -e "📡 虚拟LaserScan: ${RED}无数据${NC}"
    fi
    
    # 检查融合状态
    sources=$(ros2 param get /local_costmap/local_costmap observation_sources 2>/dev/null)
    if [[ "$sources" == *"ultrasonic_scan"* ]]; then
        echo -e "🔗 Nav2融合: ${GREEN}✓ 已启用${NC}"
    else
        echo -e "🔗 Nav2融合: ${YELLOW}⚠ 未检测到${NC}"
    fi
    
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    echo -e "${CYAN}提示：${NC}"
    echo "  • 绿色数字 = 正常距离"
    echo "  • 红色数字 = 近距离警告 (<0.5m)"
    echo "  • 在RViz2中查看绿色点云验证可视化"
    echo ""
    
    sleep 1
done




