#!/bin/bash
# 超声波Nav2融合系统测试脚本
# 用于快速验证融合配置是否正确

echo "=========================================="
echo "  超声波Nav2融合系统测试工具"
echo "=========================================="
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 测试函数
check_topic() {
    local topic=$1
    local name=$2
    
    echo -n "检查话题 $name ($topic)... "
    if ros2 topic list | grep -q "^$topic$"; then
        echo -e "${GREEN}✓ 存在${NC}"
        return 0
    else
        echo -e "${RED}✗ 不存在${NC}"
        return 1
    fi
}

check_node() {
    local node=$1
    local name=$2
    
    echo -n "检查节点 $name ($node)... "
    if ros2 node list | grep -q "$node"; then
        echo -e "${GREEN}✓ 运行中${NC}"
        return 0
    else
        echo -e "${RED}✗ 未运行${NC}"
        return 1
    fi
}

check_param() {
    local node=$1
    local param=$2
    local expected=$3
    local name=$4
    
    echo -n "检查参数 $name... "
    actual=$(ros2 param get $node $param 2>/dev/null | grep -oP '(?<=String value is: ).*')
    
    if [[ "$actual" == *"$expected"* ]]; then
        echo -e "${GREEN}✓ 正确 ($expected)${NC}"
        return 0
    else
        echo -e "${RED}✗ 错误 (期望: $expected, 实际: $actual)${NC}"
        return 1
    fi
}

get_topic_hz() {
    local topic=$1
    timeout 3 ros2 topic hz $topic 2>/dev/null | grep -oP '(?<=average rate: )[0-9.]+'
}

# ==================== 测试开始 ====================

echo -e "${BLUE}[1/6] 检查ROS2环境${NC}"
if [ -z "$ROS_DISTRO" ]; then
    echo -e "${RED}✗ ROS2环境未配置${NC}"
    echo "   请运行: source /opt/ros/humble/setup.bash"
    exit 1
else
    echo -e "${GREEN}✓ ROS_DISTRO: $ROS_DISTRO${NC}"
fi
echo ""

echo -e "${BLUE}[2/6] 检查核心节点${NC}"
check_node "e08_ultrasonic_node" "E08超声波节点"
check_node "ultrasonic_to_laserscan" "超声波转换节点"
check_node "local_costmap" "局部代价地图"
echo ""

echo -e "${BLUE}[3/6] 检查传感器话题${NC}"
check_topic "/scan" "激光雷达"
check_topic "/ultrasonic/front" "前部超声波"
check_topic "/ultrasonic/middle" "中部超声波"
check_topic "/ultrasonic/back" "后部超声波"
check_topic "/ultrasonic_scan" "虚拟LaserScan"
echo ""

echo -e "${BLUE}[4/6] 检查话题频率${NC}"
echo -n "测量 /ultrasonic_scan 频率... "
hz=$(get_topic_hz "/ultrasonic_scan")
if [ -n "$hz" ]; then
    echo -e "${GREEN}$hz Hz${NC}"
    if (( $(echo "$hz >= 8.0" | bc -l) )); then
        echo -e "${GREEN}✓ 频率正常 (≥8Hz)${NC}"
    else
        echo -e "${YELLOW}⚠ 频率偏低 (<8Hz)${NC}"
    fi
else
    echo -e "${RED}✗ 无数据${NC}"
fi
echo ""

echo -e "${BLUE}[5/6] 检查融合配置${NC}"
echo -n "检查local_costmap观测源... "
sources=$(ros2 param get /local_costmap/local_costmap observation_sources 2>/dev/null)
if [[ "$sources" == *"scan"* ]] && [[ "$sources" == *"ultrasonic_scan"* ]]; then
    echo -e "${GREEN}✓ 包含scan和ultrasonic_scan${NC}"
else
    echo -e "${RED}✗ 配置错误${NC}"
    echo "   当前: $sources"
    echo "   期望: scan ultrasonic_scan"
fi
echo ""

echo -e "${BLUE}[6/6] 实时数据监测 (5秒)${NC}"
echo "正在采集传感器数据..."

# 采集5秒数据
timeout 5 ros2 topic echo /ultrasonic/front --field range --once > /tmp/front_data.txt 2>/dev/null &
timeout 5 ros2 topic echo /ultrasonic/middle --field range --once > /tmp/middle_data.txt 2>/dev/null &
timeout 5 ros2 topic echo /ultrasonic/back --field range --once > /tmp/back_data.txt 2>/dev/null &

sleep 5

# 读取数据
front=$(cat /tmp/front_data.txt 2>/dev/null | tr -d '\n')
middle=$(cat /tmp/middle_data.txt 2>/dev/null | tr -d '\n')
back=$(cat /tmp/back_data.txt 2>/dev/null | tr -d '\n')

echo ""
echo "当前传感器读数:"
echo "  前部: ${front:-N/A} m"
echo "  中部: ${middle:-N/A} m"
echo "  后部: ${back:-N/A} m"

# 清理临时文件
rm -f /tmp/front_data.txt /tmp/middle_data.txt /tmp/back_data.txt

echo ""
echo "=========================================="
echo -e "${GREEN}测试完成！${NC}"
echo "=========================================="
echo ""
echo "如需查看实时融合效果，请运行:"
echo "  rviz2"
echo ""
echo "在RViz中添加:"
echo "  1. LaserScan - /scan (红色)"
echo "  2. LaserScan - /ultrasonic_scan (绿色)"
echo "  3. Map - /local_costmap/costmap"
echo "  4. TF"
echo ""



