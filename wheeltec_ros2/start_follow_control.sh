#!/bin/bash
# ============================================
# WebSocket跟随控制节点启动脚本 (robot_13)
# ============================================
#
# 功能：
#   - 连接到WebSocket服务器的robot_13频道
#   - 监听跟随控制命令
#   - flagType=1时启动UWB跟随
#   - flagType=0时切换到遥控模式
#
# 使用方法：
#   ./start_follow_control.sh        # 启动
#   ./start_follow_control.sh stop   # 停止
# ============================================

WORKSPACE=~/wheeltec_ros2
SETUP_FILE=$WORKSPACE/install/setup.bash

# 检查 ROS2 环境文件是否存在
if [ ! -f "$SETUP_FILE" ]; then
  echo "❌ 找不到 ROS2 环境文件: $SETUP_FILE"
  exit 1
fi

# 停止功能
if [ "$1" == "stop" ]; then
  echo "🛑 停止WebSocket跟随控制节点..."
  pkill -f "ws_follow_control_node"
  sleep 1
  echo "✅ 已停止跟随控制节点。"
  exit 0
fi

# 启动功能
echo "🚀 正在启动WebSocket跟随控制节点 (robot_13)..."
source $SETUP_FILE

# 启动节点
ros2 launch ws_nav_bridge ws_follow_control.launch.py

# 如果launch文件不存在，直接运行节点
if [ $? -ne 0 ]; then
  echo "⚠️ Launch文件启动失败，尝试直接运行节点..."
  ros2 run ws_nav_bridge ws_follow_control_node
fi



