#!/bin/bash

echo "📊 实时避障监控面板"
echo "=================="

# 检查系统是否运行
if ! ros2 node list | grep -q "direction_based_avoidance_node"; then
    echo "❌ 避障系统未运行，请先启动:"
    echo "ros2 launch wheeltec_ultrasonic direction_based_ultrasonic.launch.py"
    exit 1
fi

echo "✅ 避障系统正在运行"
echo ""
echo "🎯 实时监控数据 (按Ctrl+C停止):"
echo "================================"

# 创建临时文件用于数据显示
TEMP_DIR="/tmp/ultrasonic_monitor"
mkdir -p $TEMP_DIR

# 后台监控函数
monitor_topic() {
    local topic=$1
    local label=$2
    local file=$3
    
    while true; do
        ros2 topic echo $topic --once 2>/dev/null | grep -E "(range|linear|angular)" | head -3 > $file
        sleep 0.5
    done &
}

# 启动监控
monitor_topic "/ultrasonic/front" "前传感器" "$TEMP_DIR/front.txt"
monitor_topic "/ultrasonic/back" "后传感器" "$TEMP_DIR/back.txt"  
monitor_topic "/cmd_vel" "输入速度" "$TEMP_DIR/cmd_in.txt"
monitor_topic "/cmd_vel_out" "输出速度" "$TEMP_DIR/cmd_out.txt"

# 主显示循环
while true; do
    clear
    echo "📊 实时避障监控面板 - $(date '+%H:%M:%S')"
    echo "========================================"
    
    echo ""
    echo "🔍 前方传感器:"
    if [ -f "$TEMP_DIR/front.txt" ]; then
        cat "$TEMP_DIR/front.txt" | sed 's/^/  /'
    else
        echo "  等待数据..."
    fi
    
    echo ""
    echo "🔍 后方传感器:"
    if [ -f "$TEMP_DIR/back.txt" ]; then
        cat "$TEMP_DIR/back.txt" | sed 's/^/  /'
    else
        echo "  等待数据..."
    fi
    
    echo ""
    echo "📥 输入命令:"
    if [ -f "$TEMP_DIR/cmd_in.txt" ]; then
        cat "$TEMP_DIR/cmd_in.txt" | sed 's/^/  /'
    else
        echo "  无输入..."
    fi
    
    echo ""
    echo "📤 避障输出:"
    if [ -f "$TEMP_DIR/cmd_out.txt" ]; then
        cat "$TEMP_DIR/cmd_out.txt" | sed 's/^/  /'
    else
        echo "  无输出..."
    fi
    
    echo ""
    echo "💡 控制提示:"
    echo "  发送前进: ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.2}}' --once"
    echo "  发送后退: ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: -0.2}}' --once"
    echo "  停止运动: ros2 topic pub /cmd_vel geometry_msgs/Twist '{}' --once"
    
    sleep 1
done

# 清理函数
cleanup() {
    echo ""
    echo "🧹 清理监控进程..."
    jobs -p | xargs kill 2>/dev/null
    rm -rf $TEMP_DIR
    echo "✅ 监控已停止"
    exit 0
}

# 捕获Ctrl+C
trap cleanup SIGINT

# 保持脚本运行
wait

