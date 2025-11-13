#!/bin/bash

echo "======================================"
echo "  UWB Follower 快速启动脚本"
echo "======================================"
echo ""

# 检查ROS2环境
if [ -z "$ROS_DISTRO" ]; then
    echo "? 错误: 未找到ROS2环境"
    echo "请先source ROS2环境:"
    echo "  source /opt/ros/humble/setup.bash"
    exit 1
fi

echo "? 检测到ROS2发行版: $ROS_DISTRO"
echo ""

# 检查是否在正确的目录
if [ ! -f "package.xml" ]; then
    echo "? 错误: 请在uwb_follower_ros2目录下运行此脚本"
    exit 1
fi

# 编译
echo "[1/3] 编译包..."
cd ../..
colcon build --packages-select uwb_follower_ros2
if [ $? -ne 0 ]; then
    echo "? 编译失败"
    exit 1
fi
echo "? 编译成功"
echo ""

# Source环境
echo "[2/3] 加载工作空间..."
source install/setup.bash
echo "? 工作空间已加载"
echo ""

# 启动节点
echo "[3/3] 启动UWB跟随节点..."
echo "======================================"
echo ""
echo "? 订阅话题: /tag_trans_data"
echo "? 发布话题: /cmd_vel"
echo "? 目标距离: 0.8米"
echo ""
echo "按 Ctrl+C 停止节点"
echo ""

ros2 launch uwb_follower_ros2 uwb_follower.launch.py

