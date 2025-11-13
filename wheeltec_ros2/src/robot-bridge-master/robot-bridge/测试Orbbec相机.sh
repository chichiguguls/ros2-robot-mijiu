#!/bin/bash
# Orbbec相机测试脚本

echo "======================================"
echo "  Orbbec相机功能测试"
echo "======================================"
echo ""

# 颜色定义
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查ROS2环境
if [ -z "$ROS_DISTRO" ]; then
    echo -e "${RED}❌ ROS2环境未加载${NC}"
    echo "   请运行: source ~/wheeltec_ros2/install/setup.bash"
    exit 1
fi

echo "1. 检查Orbbec相机节点是否运行..."
if ros2 node list 2>/dev/null | grep -q "orbbec_camera"; then
    echo -e "${GREEN}✅ Orbbec相机节点已运行${NC}"
else
    echo -e "${YELLOW}⚠️  Orbbec相机节点未运行${NC}"
    echo "   启动命令: ros2 run orbbec_camera orbbec_camera_node --ros-args -p enable_depth:=true -p enable_color:=true"
    echo ""
    echo "是否现在启动Orbbec相机节点? (y/n)"
    read -r response
    if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
        echo "正在启动Orbbec相机节点..."
        ros2 run orbbec_camera orbbec_camera_node --ros-args -p enable_depth:=true -p enable_color:=true &
        CAMERA_PID=$!
        echo "相机节点PID: $CAMERA_PID"
        sleep 3
    else
        echo "请手动启动相机节点后重新运行此脚本"
        exit 1
    fi
fi

echo ""
echo "2. 检查相机话题..."

# 检查彩色图像话题
echo -n "   /color/image_raw... "
if ros2 topic list 2>/dev/null | grep -q "/color/image_raw"; then
    echo -e "${GREEN}✅${NC}"
    
    # 检查图像数据
    echo -n "   检查图像数据... "
    timeout 3 ros2 topic echo /color/image_raw --once &>/dev/null
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ 有数据${NC}"
        
        # 检查图像频率
        echo "   检查图像频率..."
        timeout 5 ros2 topic hz /color/image_raw
    else
        echo -e "${RED}❌ 无数据${NC}"
    fi
else
    echo -e "${RED}❌ 不存在${NC}"
fi

echo ""

# 检查相机内参话题
echo -n "   /color/camera_info... "
if ros2 topic list 2>/dev/null | grep -q "/color/camera_info"; then
    echo -e "${GREEN}✅${NC}"
    
    # 检查内参数据
    echo -n "   检查内参数据... "
    timeout 3 ros2 topic echo /color/camera_info --once &>/dev/null
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ 有数据${NC}"
        
        # 显示相机内参信息
        echo "   相机内参信息:"
        timeout 3 ros2 topic echo /color/camera_info --once 2>/dev/null | grep -E "(width|height|k):"
    else
        echo -e "${RED}❌ 无数据${NC}"
    fi
else
    echo -e "${RED}❌ 不存在${NC}"
fi

echo ""
echo "3. 检查深度话题（可选）..."

# 检查深度图像话题
echo -n "   /depth/image_raw... "
if ros2 topic list 2>/dev/null | grep -q "/depth/image_raw"; then
    echo -e "${GREEN}✅${NC}"
else
    echo -e "${YELLOW}⚠️  不存在（深度功能可选）${NC}"
fi

echo ""
echo "======================================"
echo "  测试完成"
echo "======================================"
echo ""

# 如果启动了相机节点，询问是否保持运行
if [ ! -z "$CAMERA_PID" ]; then
    echo "相机节点正在后台运行 (PID: $CAMERA_PID)"
    echo "是否保持相机节点运行? (y/n)"
    read -r response
    if [[ ! "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
        echo "正在停止相机节点..."
        kill $CAMERA_PID
        echo "相机节点已停止"
    else
        echo "相机节点将继续运行"
        echo "停止命令: kill $CAMERA_PID"
    fi
fi

echo ""
echo "如果所有检查都通过，可以运行完整的环境检查:"
echo "  ./检查环境.sh"
echo ""
echo "然后启动robot-bridge:"
echo "  ./startup.sh"
