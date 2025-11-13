#!/bin/bash
# 一拖四超声波雷达调试脚本

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}   一拖四超声波雷达 - 调试工具           ${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# 1. 检查节点是否运行
echo -e "${YELLOW}[1/6] 检查节点状态...${NC}"
if ros2 node list | grep -q "e08_ultrasonic_node"; then
    echo -e "${GREEN}✅ e08_ultrasonic_node 正在运行${NC}"
else
    echo -e "${RED}❌ e08_ultrasonic_node 未运行${NC}"
    echo -e "${YELLOW}请先启动: ros2 launch wheeltec_csb csb_ultrasonic.launch.py${NC}"
    exit 1
fi
echo ""

# 2. 检查话题
echo -e "${YELLOW}[2/6] 检查话题...${NC}"
TOPICS=$(ros2 topic list | grep ultrasonic)
if [ -z "$TOPICS" ]; then
    echo -e "${RED}❌ 没有超声波话题${NC}"
else
    echo -e "${GREEN}✅ 找到超声波话题:${NC}"
    echo "$TOPICS"
fi
echo ""

# 3. 检查话题发布者
echo -e "${YELLOW}[3/6] 检查话题发布者...${NC}"
for topic in /ultrasonic/front /ultrasonic/middle /ultrasonic/back; do
    INFO=$(ros2 topic info $topic 2>&1)
    if echo "$INFO" | grep -q "Publisher count: 0"; then
        echo -e "${RED}❌ $topic 没有发布者${NC}"
    elif echo "$INFO" | grep -q "Publisher count: 1"; then
        echo -e "${GREEN}✅ $topic 有发布者${NC}"
    else
        echo -e "${RED}❌ $topic 不存在${NC}"
    fi
done
echo ""

# 4. 检查串口
echo -e "${YELLOW}[4/6] 检查串口设备...${NC}"
SERIAL_PORT=$(ros2 param get /e08_ultrasonic_node serial_port 2>&1 | grep -oP "String value is: \K.*")
echo "配置的串口: $SERIAL_PORT"

if [ -e "$SERIAL_PORT" ]; then
    echo -e "${GREEN}✅ 串口设备存在${NC}"
    ls -la $SERIAL_PORT
    
    # 检查权限
    if [ -r "$SERIAL_PORT" ] && [ -w "$SERIAL_PORT" ]; then
        echo -e "${GREEN}✅ 串口权限正常${NC}"
    else
        echo -e "${RED}❌ 串口权限不足${NC}"
        echo -e "${YELLOW}解决: sudo chmod 666 $SERIAL_PORT${NC}"
    fi
else
    echo -e "${RED}❌ 串口设备不存在${NC}"
    echo -e "${YELLOW}可用串口:${NC}"
    ls -la /dev/ttyUSB* 2>/dev/null || echo "  没有 ttyUSB*"
    ls -la /dev/ttyCH343USB* 2>/dev/null || echo "  没有 ttyCH343USB*"
fi
echo ""

# 5. 检查数据频率
echo -e "${YELLOW}[5/6] 检查数据频率 (5秒)...${NC}"
timeout 5 ros2 topic hz /ultrasonic/front 2>&1 | grep -E "(average rate|no messages)" || echo "  超时或无数据"
echo ""

# 6. 查看节点日志
echo -e "${YELLOW}[6/6] 查看节点日志（最后20行）...${NC}"
ros2 node info /e08_ultrasonic_node 2>&1 | head -20
echo ""

# 推荐操作
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${YELLOW}📋 推荐操作:${NC}"
echo ""

if ! ros2 node list | grep -q "e08_ultrasonic_node"; then
    echo "1. 先启动节点:"
    echo "   ros2 launch wheeltec_csb csb_ultrasonic.launch.py"
    echo ""
fi

echo "2. 查看原始日志:"
echo "   ros2 run wheeltec_csb e08_ultrasonic_node --ros-args --log-level debug"
echo ""

echo "3. 尝试读取一条消息:"
echo "   ros2 topic echo /ultrasonic/front --once"
echo ""

echo "4. 检查串口原始数据:"
echo "   sudo cat $SERIAL_PORT | xxd -c 10"
echo "   (应该看到: ff XX XX XX XX XX XX XX XX XX 的10字节数据)"
echo ""

echo "5. 使用minicom查看:"
echo "   sudo minicom -D $SERIAL_PORT -b 9600"
echo ""

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

