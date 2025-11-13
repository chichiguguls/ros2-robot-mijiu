#!/bin/bash
# CSB超声波避障系统状态检查脚本

echo "=========================================="
echo "  CSB 超声波避障系统状态检查"
echo "=========================================="
echo ""

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo "【1】活动节点列表"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
ros2 node list
echo ""

echo "【2】话题列表"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
ros2 topic list
echo ""

echo "【3】超声波相关话题"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
ros2 topic list | grep ultrasonic
echo ""

echo "【4】传感器节点信息"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
ros2 node info /e08_ultrasonic_node
echo ""

echo "【5】避障节点信息"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
ros2 node info /csb_avoidance_node
echo ""

echo "【6】前方传感器话题信息"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
ros2 topic info /ultrasonic/front
echo ""

echo "【7】前方传感器当前数据（5秒）"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
timeout 5 ros2 topic echo /ultrasonic/front --field range | head -5
echo ""

echo "【8】后方传感器当前数据（5秒）"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
timeout 5 ros2 topic echo /ultrasonic/back --field range | head -5
echo ""

echo "【9】障碍物检测状态（5秒）"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
timeout 5 ros2 topic echo /obstacle_detected --field data | head -5
echo ""

echo "【10】话题发布频率"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "前方传感器频率："
timeout 5 ros2 topic hz /ultrasonic/front 2>/dev/null | grep "average rate"
echo ""
echo "后方传感器频率："
timeout 5 ros2 topic hz /ultrasonic/back 2>/dev/null | grep "average rate"
echo ""

echo "【11】关键参数"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "避障启用："
ros2 param get /csb_avoidance_node enable_avoidance 2>/dev/null
echo ""
echo "安全距离："
ros2 param get /csb_avoidance_node safety_distance 2>/dev/null
echo ""
echo "警告距离："
ros2 param get /csb_avoidance_node warning_distance 2>/dev/null
echo ""
echo "紧急距离："
ros2 param get /csb_avoidance_node emergency_distance 2>/dev/null
echo ""

echo "=========================================="
echo "  检查完成！"
echo "=========================================="


