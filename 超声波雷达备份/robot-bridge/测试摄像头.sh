#!/bin/bash
# 摄像头话题测试脚本

echo "======================================"
echo "  摄像头话题测试"
echo "======================================"
echo ""

# 颜色定义
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 检查ROS2环境
if [ -z "$ROS_DISTRO" ]; then
    echo -e "${RED}❌ ROS2环境未加载${NC}"
    echo "请运行: source ~/wheeltec_ros2/install/setup.bash"
    exit 1
fi

echo -e "${GREEN}✅ ROS2环境已加载${NC} ($ROS_DISTRO)"
echo ""

echo "======================================"
echo "  1. 查找所有摄像头话题"
echo "======================================"
echo ""

camera_topics=$(ros2 topic list 2>/dev/null | grep "/camera")

if [ -z "$camera_topics" ]; then
    echo -e "${RED}❌ 未找到任何摄像头话题${NC}"
    echo ""
    echo "请检查："
    echo "  1. 摄像头节点是否已启动"
    echo "     ros2 launch turn_on_wheeltec_robot wheeltec_camera.launch.py"
    echo ""
    echo "  2. 查看所有话题"
    echo "     ros2 topic list"
    exit 1
else
    echo -e "${GREEN}✅ 找到以下摄像头话题：${NC}"
    echo "$camera_topics" | while read -r topic; do
        echo "  • $topic"
    done
fi

echo ""
echo "======================================"
echo "  2. 检查关键话题"
echo "======================================"
echo ""

# 要检查的话题列表
key_topics=(
    "/camera/color/image_raw"
    "/camera/ir/image_raw"
    "/camera/depth/image_raw"
)

for topic in "${key_topics[@]}"; do
    echo -n "检查 $topic ... "
    if ros2 topic list 2>/dev/null | grep -q "^$topic$"; then
        echo -e "${GREEN}✅ 存在${NC}"
        
        # 检查话题类型
        topic_type=$(ros2 topic info "$topic" 2>/dev/null | grep "Type:" | awk '{print $2}')
        echo "  类型: $topic_type"
        
        # 检查发布频率（快速检查，2秒超时）
        echo -n "  频率: "
        hz_output=$(timeout 2 ros2 topic hz "$topic" 2>&1 | grep "average rate" | awk '{print $3}')
        if [ -n "$hz_output" ]; then
            echo -e "${GREEN}${hz_output} Hz${NC}"
        else
            echo -e "${YELLOW}检测中...${NC}"
        fi
    else
        echo -e "${RED}❌ 不存在${NC}"
    fi
    echo ""
done

echo "======================================"
echo "  3. 推荐配置"
echo "======================================"
echo ""

# 检查哪个话题可用
if ros2 topic list 2>/dev/null | grep -q "/camera/color/image_raw"; then
    echo -e "${BLUE}📷 推荐使用彩色摄像头${NC}"
    echo "  话题: /camera/color/image_raw"
    echo "  优点: 彩色图像，YOLO检测效果好"
    echo ""
    recommended_topic="/camera/color/image_raw"
elif ros2 topic list 2>/dev/null | grep -q "/camera/ir/image_raw"; then
    echo -e "${BLUE}📷 推荐使用红外摄像头${NC}"
    echo "  话题: /camera/ir/image_raw"
    echo "  优点: 不受光线影响，夜间可用"
    echo ""
    recommended_topic="/camera/ir/image_raw"
else
    echo -e "${YELLOW}⚠️  未找到推荐的摄像头话题${NC}"
    recommended_topic=""
fi

if [ -n "$recommended_topic" ]; then
    echo "======================================"
    echo "  4. 测试推荐话题"
    echo "======================================"
    echo ""
    
    echo "测试话题: $recommended_topic"
    echo ""
    
    read -p "是否查看详细信息？(y/n): " show_detail
    
    if [ "$show_detail" = "y" ] || [ "$show_detail" = "Y" ]; then
        echo ""
        echo "--- 话题信息 ---"
        ros2 topic info "$recommended_topic"
        
        echo ""
        echo "--- 话题频率（按Ctrl+C停止）---"
        timeout 5 ros2 topic hz "$recommended_topic" || true
        
        echo ""
        echo "--- 话题带宽 ---"
        timeout 3 ros2 topic bw "$recommended_topic" || true
    fi
fi

echo ""
echo "======================================"
echo "  测试完成"
echo "======================================"
echo ""

echo "下一步操作:"
echo "  1. 如需修改配置文件中的话题:"
echo "     ./修复摄像头话题.sh"
echo ""
echo "  2. 查看详细修改说明:"
echo "     cat 摄像头话题修正说明.md"
echo ""
echo "  3. 运行完整环境检查:"
echo "     ./检查环境.sh"
echo ""

if [ -n "$recommended_topic" ]; then
    echo -e "${GREEN}✅ 推荐话题: $recommended_topic${NC}"
fi

