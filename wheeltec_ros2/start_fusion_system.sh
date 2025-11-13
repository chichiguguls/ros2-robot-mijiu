#!/bin/bash
# 超声波Nav2融合系统 - 快速启动脚本
# 用于快速启动完整的融合避障系统

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Logo
echo -e "${CYAN}"
cat << "EOF"
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║     Wheeltec 超声波Nav2融合避障系统                    ║
║     Ultrasonic + Laser Fusion Obstacle Avoidance        ║
║                                                          ║
║     Version: 1.0                                         ║
║     Date: 2025-10-18                                     ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}\n"

# 检查ROS2环境
echo -e "${BLUE}[1/5] 检查ROS2环境...${NC}"
if [ -z "$ROS_DISTRO" ]; then
    echo -e "${RED}✗ ROS2环境未配置${NC}"
    echo "请先运行: source /opt/ros/humble/setup.bash"
    exit 1
fi
echo -e "${GREEN}✓ ROS_DISTRO: $ROS_DISTRO${NC}\n"

# 检查工作空间
echo -e "${BLUE}[2/5] 检查工作空间...${NC}"
if [ ! -f "install/setup.bash" ]; then
    echo -e "${YELLOW}⚠ 工作空间未编译，正在编译...${NC}"
    colcon build --packages-select wheeltec_csb wheeltec_nav2
    if [ $? -ne 0 ]; then
        echo -e "${RED}✗ 编译失败${NC}"
        exit 1
    fi
fi
echo -e "${GREEN}✓ 工作空间已就绪${NC}\n"

# 加载环境
echo -e "${BLUE}[3/5] 加载环境变量...${NC}"
source install/setup.bash
echo -e "${GREEN}✓ 环境已加载${NC}\n"

# 参数配置
echo -e "${BLUE}[4/5] 配置启动参数...${NC}"

# 默认参数
SERIAL_PORT="${SERIAL_PORT:-/dev/ultrasonic}"
MAP_FILE="${MAP_FILE:-}"
PARAMS_FILE="${PARAMS_FILE:-}"

# 交互式配置
echo -e "当前配置:"
echo -e "  串口: ${CYAN}$SERIAL_PORT${NC}"
echo -e "  地图: ${CYAN}${MAP_FILE:-默认地图}${NC}"
echo -e "  参数: ${CYAN}${PARAMS_FILE:-默认参数}${NC}"
echo ""

read -p "是否修改配置? (y/N): " MODIFY
if [[ "$MODIFY" =~ ^[Yy]$ ]]; then
    read -p "串口设备 [$SERIAL_PORT]: " INPUT_SERIAL
    SERIAL_PORT="${INPUT_SERIAL:-$SERIAL_PORT}"
    
    read -p "地图文件路径（可选）: " INPUT_MAP
    MAP_FILE="${INPUT_MAP:-$MAP_FILE}"
    
    read -p "参数文件路径（可选）: " INPUT_PARAMS
    PARAMS_FILE="${INPUT_PARAMS:-$PARAMS_FILE}"
fi

# 检查串口
if [ ! -e "$SERIAL_PORT" ]; then
    echo -e "${YELLOW}⚠ 警告: 串口设备 $SERIAL_PORT 不存在${NC}"
    echo "请确保:"
    echo "  1. E08模块已连接"
    echo "  2. udev规则已配置"
    echo "  3. 设备路径正确"
    echo ""
    read -p "是否继续启动? (y/N): " CONTINUE
    if [[ ! "$CONTINUE" =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo -e "${GREEN}✓ 配置完成${NC}\n"

# 构建启动命令
echo -e "${BLUE}[5/5] 启动融合系统...${NC}"
LAUNCH_CMD="ros2 launch wheeltec_nav2 nav2_with_ultrasonic_fusion.launch.py serial_port:=$SERIAL_PORT"

if [ -n "$MAP_FILE" ]; then
    LAUNCH_CMD="$LAUNCH_CMD map:=$MAP_FILE"
fi

if [ -n "$PARAMS_FILE" ]; then
    LAUNCH_CMD="$LAUNCH_CMD params_file:=$PARAMS_FILE"
fi

echo -e "${CYAN}执行命令:${NC}"
echo -e "${YELLOW}$LAUNCH_CMD${NC}\n"

echo -e "${GREEN}═══════════════════════════════════════════${NC}"
echo -e "${GREEN}  系统启动中...                           ${NC}"
echo -e "${GREEN}  请在RViz中验证融合效果                  ${NC}"
echo -e "${GREEN}  按 Ctrl+C 停止系统                       ${NC}"
echo -e "${GREEN}═══════════════════════════════════════════${NC}\n"

# 启动
exec $LAUNCH_CMD




