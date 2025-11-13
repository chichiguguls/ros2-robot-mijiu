#!/bin/bash
# E08硬件检查脚本

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}   E08硬件数据检查                        ${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

SERIAL_PORT="/dev/ultrasonic"

echo -e "${YELLOW}正在读取串口原始数据（10秒）...${NC}"
echo -e "${YELLOW}预期: 每行开头应该是 'ff'（帧头）${NC}"
echo ""

timeout 10 sudo cat $SERIAL_PORT | xxd -c 10 -g 1 | head -20

echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${YELLOW}分析结果:${NC}"
echo ""

# 检查是否有数据
DATA=$(timeout 3 sudo cat $SERIAL_PORT | xxd -l 10 2>&1)

if [ -z "$DATA" ]; then
    echo -e "${RED}❌ 串口完全没有数据${NC}"
    echo ""
    echo -e "${YELLOW}可能原因:${NC}"
    echo "  1. E08模组没有上电"
    echo "  2. USB连接断开"
    echo "  3. E08工作模式不对（应该是UART自动输出模式）"
    echo "  4. E08硬件损坏"
    echo ""
    echo -e "${YELLOW}请检查:${NC}"
    echo "  - E08模组的电源指示灯是否亮？"
    echo "  - USB线是否插紧？"
    echo "  - 尝试重新插拔USB"
    echo "  - 检查E08的工作模式设置"
else
    # 检查是否是E08格式数据
    if echo "$DATA" | grep -q "ff"; then
        echo -e "${GREEN}✅ 检测到E08数据帧（开头有ff）${NC}"
        echo ""
        echo -e "${YELLOW}数据示例:${NC}"
        echo "$DATA"
    else
        echo -e "${RED}❌ 有数据但格式不对（没有ff帧头）${NC}"
        echo ""
        echo -e "${YELLOW}实际数据:${NC}"
        echo "$DATA"
        echo ""
        echo "可能原因:"
        echo "  - 波特率设置错误（应该是9600）"
        echo "  - 不是E08设备"
        echo "  - E08固件异常"
    fi
fi

echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

