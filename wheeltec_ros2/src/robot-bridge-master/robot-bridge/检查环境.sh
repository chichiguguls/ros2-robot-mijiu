#!/bin/bash
# 环境检查脚本 - 检查所有必要的话题和节点

echo "======================================"
echo "  小车召唤功能 - 环境检查"
echo "======================================"
echo ""

# 颜色定义
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查计数
pass_count=0
fail_count=0
warn_count=0

echo "正在检查ROS2环境..."
echo ""

# 检查ROS2环境
if [ -z "$ROS_DISTRO" ]; then
    echo -e "${RED}❌ ROS2环境未加载${NC}"
    echo "   请运行: source ~/wheeltec_ros2/install/setup.bash"
    exit 1
else
    echo -e "${GREEN}✅ ROS2环境已加载${NC} ($ROS_DISTRO)"
    ((pass_count++))
fi

echo ""
echo "======================================"
echo "  检查硬件话题"
echo "======================================"
echo ""

# 检查DOA话题
echo -n "1. 检查DOA话题 (/awake_angle)... "
if ros2 topic list 2>/dev/null | grep -q "/awake_angle"; then
    echo -e "${GREEN}✅ 存在${NC}"
    ((pass_count++))
    # 检查是否有数据
    timeout 2 ros2 topic echo /awake_angle --once &>/dev/null
    if [ $? -eq 0 ]; then
        echo -e "   ${GREEN}✅ 有数据${NC}"
        ((pass_count++))
    else
        echo -e "   ${YELLOW}⚠️  无数据${NC}"
        ((warn_count++))
    fi
else
    echo -e "${RED}❌ 不存在${NC}"
    echo "   请启动麦克风阵列节点"
    ((fail_count++))
fi

echo ""

# 检查Orbbec相机话题
echo -n "2. 检查Orbbec相机话题 (/color/image_raw 和 /color/camera_info)... "
# 检查Orbbec相机的彩色图像和内参话题
color_image_exists=$(ros2 topic list 2>/dev/null | grep -c "/color/image_raw")
camera_info_exists=$(ros2 topic list 2>/dev/null | grep -c "/color/camera_info")

if [ $color_image_exists -gt 0 ] && [ $camera_info_exists -gt 0 ]; then
    echo -e "${GREEN}✅ 存在${NC}"
    ((pass_count++))
    
    echo "   彩色图像话题: /color/image_raw"
    echo "   相机内参话题: /color/camera_info"
    
    # 检查图像话题频率
    hz_output=$(timeout 3 ros2 topic hz /color/image_raw 2>&1 | grep "average rate")
    if [ $? -eq 0 ]; then
        echo -e "   ${GREEN}✅ 图像有数据${NC}"
        echo "   $hz_output"
        ((pass_count++))
    else
        echo -e "   ${YELLOW}⚠️  图像无数据${NC}"
        ((warn_count++))
    fi
    
    # 检查内参话题
    timeout 2 ros2 topic echo /color/camera_info --once &>/dev/null
    if [ $? -eq 0 ]; then
        echo -e "   ${GREEN}✅ 内参有数据${NC}"
        ((pass_count++))
    else
        echo -e "   ${YELLOW}⚠️  内参无数据${NC}"
        ((warn_count++))
    fi
else
    echo -e "${RED}❌ 不存在${NC}"
    if [ $color_image_exists -eq 0 ]; then
        echo "   缺少: /color/image_raw"
    fi
    if [ $camera_info_exists -eq 0 ]; then
        echo "   缺少: /color/camera_info"
    fi
    echo "   请启动Orbbec相机节点:"
    echo "   ros2 run orbbec_camera orbbec_camera_node --ros-args -p enable_depth:=true -p enable_color:=true"
    ((fail_count++))
fi

echo ""

# 检查里程计话题
echo -n "3. 检查里程计话题 (/odom)... "
if ros2 topic list 2>/dev/null | grep -q "/odom"; then
    echo -e "${GREEN}✅ 存在${NC}"
    ((pass_count++))
    timeout 2 ros2 topic echo /odom --once &>/dev/null
    if [ $? -eq 0 ]; then
        echo -e "   ${GREEN}✅ 有数据${NC}"
        ((pass_count++))
    else
        echo -e "   ${YELLOW}⚠️  无数据${NC}"
        ((warn_count++))
    fi
else
    echo -e "${RED}❌ 不存在${NC}"
    echo "   请启动底盘节点"
    ((fail_count++))
fi

echo ""
echo "======================================"
echo "  检查导航系统"
echo "======================================"
echo ""

# 检查导航节点
nav_nodes=("controller_server" "planner_server" "bt_navigator" "map_server" "amcl")
nav_pass=0

for node in "${nav_nodes[@]}"; do
    echo -n "检查 $node... "
    if ros2 node list 2>/dev/null | grep -q "$node"; then
        echo -e "${GREEN}✅${NC}"
        ((nav_pass++))
        ((pass_count++))
    else
        echo -e "${RED}❌${NC}"
        ((fail_count++))
    fi
done

if [ $nav_pass -lt ${#nav_nodes[@]} ]; then
    echo ""
    echo -e "${YELLOW}⚠️  导航系统未完全启动${NC}"
    echo "   请运行: ros2 launch wheeltec_robot_nav2 navigation.launch.py"
fi

echo ""
echo "======================================"
echo "  检查Python依赖"
echo "======================================"
echo ""

# 检查YOLO
echo -n "1. 检查YOLO (ultralytics)... "
if python3 -c "from ultralytics import YOLO" 2>/dev/null; then
    echo -e "${GREEN}✅ 已安装${NC}"
    ((pass_count++))
else
    echo -e "${RED}❌ 未安装${NC}"
    echo "   安装命令: ./install_vision_deps.sh"
    ((fail_count++))
fi

# 检查OpenCV
echo -n "2. 检查OpenCV... "
if python3 -c "import cv2" 2>/dev/null; then
    echo -e "${GREEN}✅ 已安装${NC}"
    ((pass_count++))
else
    echo -e "${RED}❌ 未安装${NC}"
    echo "   安装命令: ./install_vision_deps.sh"
    ((fail_count++))
fi

# 检查NumPy
echo -n "3. 检查NumPy... "
if python3 -c "import numpy" 2>/dev/null; then
    echo -e "${GREEN}✅ 已安装${NC}"
    ((pass_count++))
else
    echo -e "${RED}❌ 未安装${NC}"
    echo "   安装命令: pip3 install numpy"
    ((fail_count++))
fi

# 检查PyAudio
echo -n "4. 检查PyAudio... "
if python3 -c "import pyaudio" 2>/dev/null; then
    echo -e "${GREEN}✅ 已安装${NC}"
    ((pass_count++))
else
    echo -e "${RED}❌ 未安装${NC}"
    echo "   安装命令: ./安装音频依赖.sh"
    ((fail_count++))
fi

echo ""
echo "======================================"
echo "  检查摘要"
echo "======================================"
echo ""
echo -e "${GREEN}通过: $pass_count${NC}"
echo -e "${YELLOW}警告: $warn_count${NC}"
echo -e "${RED}失败: $fail_count${NC}"
echo ""

if [ $fail_count -eq 0 ]; then
    echo -e "${GREEN}✅ 所有检查通过！可以启动robot-bridge${NC}"
    echo ""
    echo "启动命令:"
    echo "  cd /home/wheeltec/Music/robot-bridge/robot-bridge-master/robot-bridge"
    echo "  python3 app/main.py"
    echo ""
    echo "或使用快速启动脚本:"
    echo "  ./快速启动.sh"
    exit 0
else
    echo -e "${RED}❌ 有 $fail_count 项检查失败${NC}"
    echo ""
    echo "请解决上述问题后再启动"
    exit 1
fi



