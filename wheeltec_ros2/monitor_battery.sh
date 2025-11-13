#!/bin/bash
# 电池电量实时监控脚本（支持12V和24V电池）

RED='\033[0;31m'
YELLOW='\033[1;33m'
GREEN='\033[0;32m'
CYAN='\033[0;36m'
BLUE='\033[0;34m'
NC='\033[0m'

# 计算24V电池百分比
calculate_percentage_24v() {
    local voltage=$1
    local percentage=0
    
    # 使用awk替代bc，避免特殊字符问题
    if awk "BEGIN {exit !($voltage >= 24.5)}"; then
        percentage=100
    elif awk "BEGIN {exit !($voltage >= 24.0)}"; then
        percentage=$(awk "BEGIN {printf \"%.0f\", 95 + ($voltage - 24.0) / 0.5 * 5}")
    elif awk "BEGIN {exit !($voltage >= 23.0)}"; then
        percentage=$(awk "BEGIN {printf \"%.0f\", 85 + ($voltage - 23.0) / 1.0 * 10}")
    elif awk "BEGIN {exit !($voltage >= 22.5)}"; then
        percentage=$(awk "BEGIN {printf \"%.0f\", 70 + ($voltage - 22.5) / 0.5 * 15}")
    elif awk "BEGIN {exit !($voltage >= 22.0)}"; then
        percentage=$(awk "BEGIN {printf \"%.0f\", 45 + ($voltage - 22.0) / 0.5 * 25}")
    elif awk "BEGIN {exit !($voltage >= 21.5)}"; then
        percentage=$(awk "BEGIN {printf \"%.0f\", 20 + ($voltage - 21.5) / 0.5 * 25}")
    elif awk "BEGIN {exit !($voltage >= 21.0)}"; then
        percentage=$(awk "BEGIN {printf \"%.0f\", 10 + ($voltage - 21.0) / 0.5 * 10}")
    elif awk "BEGIN {exit !($voltage >= 20.0)}"; then
        percentage=$(awk "BEGIN {printf \"%.0f\", 2 + ($voltage - 20.0) / 1.0 * 8}")
    else
        percentage=0
    fi
    
    printf "%.0f" $percentage
}

# 计算12V电池百分比
calculate_percentage_12v() {
    local voltage=$1
    local percentage=0
    
    # 使用awk替代bc，避免特殊字符问题
    if awk "BEGIN {exit !($voltage >= 12.6)}"; then
        percentage=100
    elif awk "BEGIN {exit !($voltage >= 12.0)}"; then
        percentage=$(awk "BEGIN {printf \"%.0f\", 80 + ($voltage - 12.0) / 0.6 * 20}")
    elif awk "BEGIN {exit !($voltage >= 11.5)}"; then
        percentage=$(awk "BEGIN {printf \"%.0f\", 60 + ($voltage - 11.5) / 0.5 * 20}")
    elif awk "BEGIN {exit !($voltage >= 11.0)}"; then
        percentage=$(awk "BEGIN {printf \"%.0f\", 40 + ($voltage - 11.0) / 0.5 * 20}")
    elif awk "BEGIN {exit !($voltage >= 10.5)}"; then
        percentage=$(awk "BEGIN {printf \"%.0f\", 20 + ($voltage - 10.5) / 0.5 * 20}")
    elif awk "BEGIN {exit !($voltage >= 10.0)}"; then
        percentage=$(awk "BEGIN {printf \"%.0f\", 10 + ($voltage - 10.0) / 0.5 * 10}")
    else
        percentage=5
    fi
    
    printf "%.0f" $percentage
}

# 生成电量条
get_battery_bar() {
    local percentage=$1
    local bar=""
    local filled=$((percentage / 5))
    local empty=$((20 - filled))
    
    for ((i=0; i<filled; i++)); do bar="${bar}█"; done
    for ((i=0; i<empty; i++)); do bar="${bar}░"; done
    
    echo "$bar"
}

echo -e "${CYAN}小车电池电量实时监控${NC}"
echo "按 Ctrl+C 停止"
echo ""

while true; do
    clear
    echo -e "${CYAN}══════════════════════════════════════${NC}"
    echo -e "${CYAN}      小车电池电量监控                ${NC}"
    echo -e "${CYAN}══════════════════════════════════════${NC}"
    echo ""
    
    # 获取电压
    voltage=$(timeout 1 ros2 topic echo /PowerVoltage --field data --once 2>/dev/null | tr -d '\n')
    
    if [ -n "$voltage" ]; then
        # 判断是12V还是24V电池（使用awk）
        if awk "BEGIN {exit !($voltage > 18.0)}"; then
            # 24V电池
            battery_type="24V"
            percentage=$(calculate_percentage_24v $voltage)
        else
            # 12V电池
            battery_type="12V"
            percentage=$(calculate_percentage_12v $voltage)
        fi
        
        # 根据百分比判断状态
        if (( $percentage >= 80 )); then
            status="${GREEN}🔋 良好${NC}"
        elif (( $percentage >= 60 )); then
            status="${GREEN}🔋 正常${NC}"
        elif (( $percentage >= 40 )); then
            status="${YELLOW}🟡 中等${NC}"
        elif (( $percentage >= 20 )); then
            status="${YELLOW}⚠️  偏低${NC}"
        elif (( $percentage >= 10 )); then
            status="${RED}⚠️  较低${NC}"
        else
            status="${RED}❌ 低电量！${NC}"
        fi
        
        bar=$(get_battery_bar $percentage)
        
        echo -e "电池类型: ${CYAN}${battery_type}锂电池${NC}"
        echo -e "当前电压: ${CYAN}${voltage} V${NC}"
        echo -e "电量百分比: ${CYAN}${percentage}%${NC}"
        echo -e "电池状态: ${status}"
        echo -e "电量条:   [${bar}]"
        
        # 充电状态
        charging=$(timeout 1 ros2 topic echo /robot_charging_flag --field data --once 2>/dev/null | tr -d '\n')
        if [ "$charging" == "true" ]; then
            echo -e "充电状态: ${GREEN}⚡ 正在充电${NC}"
        elif [ "$charging" == "false" ]; then
            echo -e "充电状态: 未充电"
        fi
        
    else
        echo -e "${RED}⚫ 无法获取电池数据${NC}"
        echo ""
        echo "可能原因："
        echo "  1. 底盘节点未启动"
        echo "  2. 串口连接断开"
        echo "  3. 话题 /PowerVoltage 不存在"
        echo ""
        echo "请检查："
        echo "  ros2 node list | grep wheeltec"
        echo "  ros2 topic list | grep Power"
    fi
    
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    echo "电压参考（12V锂电池）："
    echo -e "  ${GREEN}满电${NC}: 12.6V - 13.2V"
    echo -e "  ${GREEN}正常${NC}: 11.5V - 12.6V"
    echo -e "  ${YELLOW}偏低${NC}: 11.0V - 11.5V  ⚠️  建议充电"
    echo -e "  ${RED}低电${NC}: <11.0V        ❌ 请立即充电！"
    
    sleep 2
done

