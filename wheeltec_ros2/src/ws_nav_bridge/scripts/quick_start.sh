#!/bin/bash

###############################################################################
# WebSocket导航桥接节点 - 快速启动脚本
###############################################################################

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=========================================="
echo "WebSocket导航桥接节点 - 快速启动"
echo -e "==========================================${NC}"

# 检查是否在正确的目录
if [ ! -d "src/ws_nav_bridge" ]; then
    echo -e "${RED}❌ 错误: 请在 wheeltec_ros2 根目录下运行此脚本${NC}"
    exit 1
fi

# 检查是否已编译
if [ ! -d "install/ws_nav_bridge" ]; then
    echo -e "${YELLOW}⚠️  包未编译，正在编译...${NC}"
    colcon build --packages-select ws_nav_bridge
    
    if [ $? -ne 0 ]; then
        echo -e "${RED}❌ 编译失败${NC}"
        exit 1
    fi
    
    echo -e "${GREEN}✅ 编译成功${NC}"
fi

# Source环境
echo -e "${BLUE}📦 加载ROS2环境...${NC}"
source install/setup.bash

# 获取机器人ID（可选参数）
ROBOT_ID=${1:-robot_001}

echo ""
echo -e "${GREEN}=========================================="
echo "启动参数:"
echo "  机器人ID: ${ROBOT_ID}"
echo "  服务器: ws://websocket.lovelyrobot.cn:8874"
echo -e "==========================================${NC}"
echo ""

# 启动节点
echo -e "${BLUE}🚀 启动WebSocket导航桥接节点...${NC}"
echo ""

ros2 launch ws_nav_bridge ws_nav_bridge.launch.py robot_id:=${ROBOT_ID}

