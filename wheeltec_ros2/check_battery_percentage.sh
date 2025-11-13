#!/bin/bash
# 电池电量百分比查看脚本
# 基于Wheeltec 2A放电曲线计算电量百分比

RED='\033[0;31m'
YELLOW='\033[1;33m'
GREEN='\033[0;32m'
CYAN='\033[0;36m'
BLUE='\033[0;34m'
NC='\033[0m'

# 根据24V电池放电曲线计算电量百分比
calculate_percentage() {
    local voltage=$1
    local percentage=0
    
    # 基于2A放电曲线的电压-电量对应关系
    # 使用awk替代bc，避免特殊字符问题
    if awk "BEGIN {exit !($voltage >= 24.5)}"; then
        percentage=100
    elif awk "BEGIN {exit !($voltage >= 24.0)}"; then
        # 24.0-24.5V: 95-100%
        percentage=$(awk "BEGIN {printf \"%.0f\", 95 + ($voltage - 24.0) / 0.5 * 5}")
    elif awk "BEGIN {exit !($voltage >= 23.5)}"; then
        # 23.5-24.0V: 90-95%
        percentage=$(awk "BEGIN {printf \"%.0f\", 90 + ($voltage - 23.5) / 0.5 * 5}")
    elif awk "BEGIN {exit !($voltage >= 23.0)}"; then
        # 23.0-23.5V: 85-90%
        percentage=$(awk "BEGIN {printf \"%.0f\", 85 + ($voltage - 23.0) / 0.5 * 5}")
    elif awk "BEGIN {exit !($voltage >= 22.8)}"; then
        # 22.8-23.0V: 80-85%
        percentage=$(awk "BEGIN {printf \"%.0f\", 80 + ($voltage - 22.8) / 0.2 * 5}")
    elif awk "BEGIN {exit !($voltage >= 22.5)}"; then
        # 22.5-22.8V: 70-80% (平台期)
        percentage=$(awk "BEGIN {printf \"%.0f\", 70 + ($voltage - 22.5) / 0.3 * 10}")
    elif awk "BEGIN {exit !($voltage >= 22.0)}"; then
        # 22.0-22.5V: 45-70% (缓慢下降)
        percentage=$(awk "BEGIN {printf \"%.0f\", 45 + ($voltage - 22.0) / 0.5 * 25}")
    elif awk "BEGIN {exit !($voltage >= 21.5)}"; then
        # 21.5-22.0V: 20-45% (继续缓降)
        percentage=$(awk "BEGIN {printf \"%.0f\", 20 + ($voltage - 21.5) / 0.5 * 25}")
    elif awk "BEGIN {exit !($voltage >= 21.3)}"; then
        # 21.3-21.5V: 15-20% (开始快速下降)
        percentage=$(awk "BEGIN {printf \"%.0f\", 15 + ($voltage - 21.3) / 0.2 * 5}")
    elif awk "BEGIN {exit !($voltage >= 21.0)}"; then
        # 21.0-21.3V: 10-15% (快速下降)
        percentage=$(awk "BEGIN {printf \"%.0f\", 10 + ($voltage - 21.0) / 0.3 * 5}")
    elif awk "BEGIN {exit !($voltage >= 20.5)}"; then
        # 20.5-21.0V: 5-10%
        percentage=$(awk "BEGIN {printf \"%.0f\", 5 + ($voltage - 20.5) / 0.5 * 5}")
    elif awk "BEGIN {exit !($voltage >= 20.0)}"; then
        # 20.0-20.5V: 2-5%
        percentage=$(awk "BEGIN {printf \"%.0f\", 2 + ($voltage - 20.0) / 0.5 * 3}")
    else
        # <20.0V: 0-2%
        percentage=$(awk "BEGIN {printf \"%.0f\", $voltage / 20.0 * 2}")
    fi
    
    # 限制范围0-100
    if [ $percentage -gt 100 ]; then
        percentage=100
    elif [ $percentage -lt 0 ]; then
        percentage=0
    fi
    
    # 四舍五入到整数
    printf "%.0f" $percentage
}

# 获取电池状态描述
get_battery_status() {
    local percentage=$1
    
    if (( $percentage >= 80 )); then
        echo -e "${GREEN}🔋 良好${NC}"
    elif (( $percentage >= 60 )); then
        echo -e "${GREEN}🔋 正常${NC}"
    elif (( $percentage >= 40 )); then
        echo -e "${YELLOW}🟡 中等${NC}"
    elif (( $percentage >= 20 )); then
        echo -e "${YELLOW}⚠️  偏低${NC}"
    elif (( $percentage >= 10 )); then
        echo -e "${RED}⚠️  较低${NC}"
    else
        echo -e "${RED}❌ 低电量${NC}"
    fi
}

# 生成电量条
get_battery_bar() {
    local percentage=$1
    local bar_length=20
    local filled=$(echo "$percentage * $bar_length / 100" | bc)
    local empty=$((bar_length - filled))
    
    local bar=""
    for ((i=0; i<filled; i++)); do
        bar="${bar}█"
    done
    for ((i=0; i<empty; i++)); do
        bar="${bar}░"
    done
    
    echo "$bar"
}

# 主函数
main() {
    clear
    echo -e "${CYAN}══════════════════════════════════════${NC}"
    echo -e "${CYAN}   Wheeltec 24V电池电量查看工具      ${NC}"
    echo -e "${CYAN}══════════════════════════════════════${NC}"
    echo ""
    
    # 获取电压（增加重试和更详细的错误处理）
    voltage=$(timeout 3 ros2 topic echo /PowerVoltage --field data --once 2>&1)
    
    # 检查是否包含警告信息
    if [[ "$voltage" == *"does not appear to be published"* ]] || [[ "$voltage" == *"WARNING"* ]]; then
        echo -e "${RED}❌ 无法获取电池电压数据${NC}"
        echo ""
        echo "错误：/PowerVoltage 话题未发布"
        echo ""
        echo -e "${YELLOW}可能原因：${NC}"
        echo "  1. 底盘节点未启动"
        echo "  2. 串口连接断开"
        echo "  3. 底盘电源未开启"
        echo ""
        echo -e "${CYAN}解决方法：${NC}"
        echo "  1. 检查底盘节点："
        echo "     ros2 node list | grep wheeltec"
        echo ""
        echo "  2. 启动底盘节点："
        echo "     ros2 launch turn_on_wheeltec_robot turn_on_wheeltec_robot.launch.py"
        echo ""
        echo "  3. 检查话题："
        echo "     ros2 topic list | grep PowerVoltage"
        exit 1
    fi
    
    # 清理数据（移除可能的空格和换行）
    voltage=$(echo "$voltage" | tr -d '\n' | tr -d ' ' | grep -oP '[0-9]+\.?[0-9]*')
    
    if [ -z "$voltage" ]; then
        echo -e "${RED}❌ 电压数据格式错误${NC}"
        exit 1
    fi
    
    # 计算电量百分比
    percentage=$(calculate_percentage $voltage)
    
    # 获取状态
    status=$(get_battery_status $percentage)
    
    # 获取电量条
    battery_bar=$(get_battery_bar $percentage)
    
    # 显示结果
    echo -e "${BLUE}━━━ 电池信息 ━━━${NC}"
    echo -e "当前电压: ${CYAN}${voltage} V${NC}"
    echo -e "电量百分比: ${CYAN}${percentage}%${NC}"
    echo -e "电池状态: ${status}"
    echo -e "电量显示: [${battery_bar}]"
    
    # 充电状态
    charging=$(timeout 1 ros2 topic echo /robot_charging_flag --field data --once 2>/dev/null | tr -d '\n')
    if [ "$charging" == "true" ]; then
        echo -e "充电状态: ${GREEN}⚡ 正在充电${NC}"
    elif [ "$charging" == "false" ]; then
        echo -e "充电状态: 未充电"
    fi
    
    echo ""
    echo -e "${BLUE}━━━ 电压-电量参考 ━━━${NC}"
    echo "24V锂电池放电曲线："
    echo -e "  ${GREEN}24.5V - 24.0V${NC} → 100% - 95%  (满电)"
    echo -e "  ${GREEN}24.0V - 23.0V${NC} → 95% - 85%   (很好)"
    echo -e "  ${GREEN}23.0V - 22.5V${NC} → 85% - 70%   (良好)"
    echo -e "  ${GREEN}22.5V - 22.0V${NC} → 70% - 45%   (正常-平台期)"
    echo -e "  ${YELLOW}22.0V - 21.5V${NC} → 45% - 20%   (中等)"
    echo -e "  ${YELLOW}21.5V - 21.0V${NC} → 20% - 10%   (偏低)"
    echo -e "  ${RED}21.0V - 20.0V${NC} → 10% - 2%    (低电)⚠️"
    echo -e "  ${RED}<20.0V${NC}        → <2%         (极低)❌"
    
    echo ""
    
    # 给出建议
    if (( $percentage < 20 )); then
        echo -e "${RED}⚠️⚠️⚠️ 警告：电量过低，请尽快充电！${NC}"
    elif (( $percentage < 40 )); then
        echo -e "${YELLOW}⚠️ 提示：电量偏低，建议充电。${NC}"
    fi
}

# 实时监控模式
monitor_mode() {
    while true; do
        main
        echo ""
        echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo "按 Ctrl+C 停止监控 | 每3秒更新一次"
        sleep 3
    done
}

# 检查参数
if [ "$1" == "-m" ] || [ "$1" == "--monitor" ]; then
    echo "进入实时监控模式..."
    monitor_mode
else
    main
fi

