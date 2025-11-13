#!/bin/bash
# ============================================
# 启动或停止 uwb_follower_ros2 与 stm32_usart_ros2
# ============================================

WORKSPACE=~/wheeltec_ros2
SETUP_FILE=$WORKSPACE/install/setup.bash

UWB_CMD="ros2 run uwb_follower_ros2 uwb_follower.py"
USART_CMD="ros2 run stm32_usart_ros2 usart_node"

# 检查 ROS2 环境文件是否存在
if [ ! -f "$SETUP_FILE" ]; then
  echo "❌ 找不到 ROS2 环境文件: $SETUP_FILE"
  exit 1
fi

# 停止功能
if [ "$1" == "stop" ]; then
  echo "🛑 停止正在运行的 ROS2 节点..."
  pkill -f "uwb_follower_ros2"
  pkill -f "stm32_usart_ros2"
  sleep 1
  echo "✅ 已停止所有相关节点。"
  exit 0
fi

# 启动功能
echo "🚀 正在启动两个 ROS2 节点..."
source $SETUP_FILE

# 启动 STM32 节点
gnome-terminal --title="STM32 USART Node" -- bash -c "source $SETUP_FILE; echo '启动 stm32_usart_ros2 节点...'; $USART_CMD; exec bash"

# 延迟 2 秒后启动 UWB 节点
sleep 1
gnome-terminal --title="UWB Follower Node" -- bash -c "source $SETUP_FILE; echo '启动 uwb_follower_ros2 节点...'; $UWB_CMD; exec bash"

# 检查节点启动情况
sleep 3
if pgrep -f "uwb_follower_ros2" >/dev/null && pgrep -f "stm32_usart_ros2" >/dev/null; then
  echo "✅ 两个节点已成功启动！"
else
  echo "⚠️ 有节点可能启动失败，请检查终端输出。"
fi

echo "🧩 使用 './start_uwb_and_usart.sh stop' 可一键停止。"
