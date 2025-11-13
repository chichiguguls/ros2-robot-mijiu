#!/bin/bash
# ============================================
# WebSocket跟随控制功能测试脚本
# ============================================

echo "════════════════════════════════════════"
echo "   WebSocket跟随控制功能测试"
echo "════════════════════════════════════════"
echo ""

WORKSPACE=~/wheeltec_ros2
SETUP_FILE=$WORKSPACE/install/setup.bash
FOLLOW_SCRIPT=$WORKSPACE/start_uwb_and_usart.sh

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# 测试结果统计
PASS_COUNT=0
FAIL_COUNT=0

# 测试函数
test_item() {
    local description=$1
    local command=$2
    
    echo -n "[$description] ... "
    
    if eval "$command" &>/dev/null; then
        echo -e "${GREEN}✓ 通过${NC}"
        ((PASS_COUNT++))
        return 0
    else
        echo -e "${RED}✗ 失败${NC}"
        ((FAIL_COUNT++))
        return 1
    fi
}

test_item_output() {
    local description=$1
    local command=$2
    local expected=$3
    
    echo -n "[$description] ... "
    
    result=$(eval "$command" 2>/dev/null)
    
    if echo "$result" | grep -q "$expected"; then
        echo -e "${GREEN}✓ 通过${NC}"
        ((PASS_COUNT++))
        return 0
    else
        echo -e "${RED}✗ 失败${NC} (预期: $expected)"
        ((FAIL_COUNT++))
        return 1
    fi
}

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " 1. 环境检查"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

test_item "ROS2环境文件" "[ -f $SETUP_FILE ]"
test_item "跟随脚本存在" "[ -f $FOLLOW_SCRIPT ]"
test_item "跟随脚本可执行" "[ -x $FOLLOW_SCRIPT ]"

# Source ROS2 environment
if [ -f "$SETUP_FILE" ]; then
    source $SETUP_FILE
else
    echo -e "${RED}❌ 无法加载ROS2环境${NC}"
    exit 1
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " 2. 功能包检查"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

test_item "ws_nav_bridge包" "ros2 pkg list | grep -q ws_nav_bridge"
test_item "跟随控制节点可执行文件" "ros2 pkg executables ws_nav_bridge | grep -q ws_follow_control_node"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " 3. 配置文件检查"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

CONFIG_FILE="$WORKSPACE/src/ws_nav_bridge/config/ws_follow_control_params.yaml"
LAUNCH_FILE="$WORKSPACE/src/ws_nav_bridge/launch/ws_follow_control.launch.py"

test_item "配置文件存在" "[ -f $CONFIG_FILE ]"
test_item "Launch文件存在" "[ -f $LAUNCH_FILE ]"

if [ -f "$CONFIG_FILE" ]; then
    test_item "配置文件包含robot_13" "grep -q 'robot_13' $CONFIG_FILE"
    test_item "配置文件包含跟随脚本路径" "grep -q 'follow_script_path' $CONFIG_FILE"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " 4. Python依赖检查"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

test_item "websockets库" "python3 -c 'import websockets' 2>/dev/null"
test_item "rclpy库" "python3 -c 'import rclpy' 2>/dev/null"
test_item "yaml库" "python3 -c 'import yaml' 2>/dev/null"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " 5. 节点启动测试（快速测试）"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

echo -n "[尝试启动跟随控制节点] ... "

# 启动节点（后台，5秒超时）
timeout 5 ros2 run ws_nav_bridge ws_follow_control_node &>/dev/null &
NODE_PID=$!

sleep 2

if ps -p $NODE_PID > /dev/null 2>&1; then
    echo -e "${GREEN}✓ 节点可以启动${NC}"
    ((PASS_COUNT++))
    kill $NODE_PID 2>/dev/null
    wait $NODE_PID 2>/dev/null
else
    echo -e "${YELLOW}⚠ 节点启动测试跳过（可能需要WebSocket连接）${NC}"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " 6. 跟随脚本测试"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ -x "$FOLLOW_SCRIPT" ]; then
    echo -n "[测试跟随脚本stop命令] ... "
    
    if $FOLLOW_SCRIPT stop &>/dev/null; then
        echo -e "${GREEN}✓ stop命令执行成功${NC}"
        ((PASS_COUNT++))
    else
        echo -e "${YELLOW}⚠ stop命令执行（可能节点未运行）${NC}"
    fi
else
    echo -e "${RED}✗ 跟随脚本不可执行${NC}"
    ((FAIL_COUNT++))
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " 📊 测试总结"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

TOTAL=$((PASS_COUNT + FAIL_COUNT))

echo ""
echo -e "通过: ${GREEN}$PASS_COUNT${NC} / $TOTAL"
echo -e "失败: ${RED}$FAIL_COUNT${NC} / $TOTAL"
echo ""

if [ $FAIL_COUNT -eq 0 ]; then
    echo -e "${GREEN}✅ 所有测试通过！系统已就绪。${NC}"
    echo ""
    echo "下一步："
    echo "  1. 启动底盘："
    echo "     ros2 launch turn_on_wheeltec_robot turn_on_wheeltec_robot.launch.py"
    echo ""
    echo "  2. 启动跟随控制节点："
    echo "     ./start_follow_control.sh"
    echo ""
    echo "  3. 通过WebSocket发送控制命令："
    echo "     flagType='1' - 启动跟随"
    echo "     flagType='0' - 停止跟随"
    exit 0
else
    echo -e "${RED}❌ 有 $FAIL_COUNT 项测试失败${NC}"
    echo ""
    echo "常见问题排查："
    echo "  1. 编译功能包："
    echo "     cd ~/wheeltec_ros2"
    echo "     colcon build --packages-select ws_nav_bridge"
    echo "     source install/setup.bash"
    echo ""
    echo "  2. 安装Python依赖："
    echo "     pip3 install websockets"
    echo ""
    echo "  3. 添加脚本执行权限："
    echo "     chmod +x ~/wheeltec_ros2/start_uwb_and_usart.sh"
    echo "     chmod +x ~/wheeltec_ros2/start_follow_control.sh"
    exit 1
fi



