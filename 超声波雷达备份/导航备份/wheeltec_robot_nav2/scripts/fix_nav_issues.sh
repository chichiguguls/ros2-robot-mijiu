#!/bin/bash

# 导航问题快速修复脚本
# Quick fix script for navigation issues

echo "🔧 导航问题快速修复工具"
echo "=========================="

# 检查是否在正确的目录
if [ ! -f "src/wheeltec_robot_nav2/param/wheeltec_params/param_mini_diff.yaml" ]; then
    echo "❌ 错误: 请在ROS2工作空间根目录运行此脚本"
    exit 1
fi

echo "🔍 检测到的问题: 控制器频率问题和路径规划失败"
echo ""

echo "请选择修复方案:"
echo "1. 使用优化参数 (推荐) - 降低计算负载"
echo "2. 重启导航系统"
echo "3. 检查系统资源"
echo "4. 运行完整诊断"
echo "5. 恢复默认参数"
echo ""
read -p "请输入选择 (1-5): " choice

case $choice in
    1)
        echo "🚀 应用优化参数配置..."
        
        # 备份原始文件
        if [ ! -f "src/wheeltec_robot_nav2/param/wheeltec_params/param_mini_diff_backup.yaml" ]; then
            cp src/wheeltec_robot_nav2/param/wheeltec_params/param_mini_diff.yaml \
               src/wheeltec_robot_nav2/param/wheeltec_params/param_mini_diff_backup.yaml
            echo "✅ 已备份原始参数文件"
        fi
        
        echo "📝 主要优化内容:"
        echo "   • 控制器频率: 20Hz → 10Hz"
        echo "   • MPPI批次大小: 2000 → 1500"
        echo "   • 时间步数: 56 → 40"
        echo "   • 最大速度: 0.5m/s → 0.4m/s"
        echo "   • 代价地图更新频率降低"
        echo "   • 增加各种容忍度参数"
        echo ""
        
        echo "🔄 使用优化参数启动导航..."
        echo "请运行以下命令:"
        echo "ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py \\"
        echo "    params:=src/wheeltec_robot_nav2/param/wheeltec_params/param_mini_diff_optimized.yaml"
        ;;
        
    2)
        echo "🔄 重启导航系统..."
        
        # 查找并终止导航相关进程
        echo "正在终止现有导航进程..."
        pkill -f "nav2"
        pkill -f "wheeltec_nav2"
        pkill -f "controller_server"
        pkill -f "planner_server"
        pkill -f "bt_navigator"
        
        sleep 2
        
        echo "✅ 进程已终止"
        echo "请重新启动导航系统:"
        echo "ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py"
        ;;
        
    3)
        echo "📊 检查系统资源..."
        
        # CPU使用率
        cpu_usage=$(top -bn1 | grep "Cpu(s)" | sed "s/.*, *\([0-9.]*\)%* id.*/\1/" | awk '{print 100 - $1}')
        echo "CPU使用率: ${cpu_usage}%"
        
        # 内存使用率
        mem_usage=$(free | grep Mem | awk '{printf("%.1f", $3/$2 * 100.0)}')
        echo "内存使用率: ${mem_usage}%"
        
        # 检查ROS2进程
        echo ""
        echo "🔍 ROS2导航进程:"
        ps aux | grep -E "(nav2|controller_server|planner_server|bt_navigator)" | grep -v grep
        
        echo ""
        echo "💡 建议:"
        if (( $(echo "$cpu_usage > 80" | bc -l) )); then
            echo "   • CPU使用率过高，建议使用优化参数"
        fi
        
        if (( $(echo "$mem_usage > 85" | bc -l) )); then
            echo "   • 内存使用率过高，建议重启系统"
        fi
        ;;
        
    4)
        echo "🔍 运行完整诊断..."
        
        # 检查ROS2环境
        if [ -z "$ROS_DISTRO" ]; then
            echo "❌ ROS2环境未设置"
            exit 1
        fi
        
        echo "✅ ROS2环境: $ROS_DISTRO"
        
        # 检查话题
        echo ""
        echo "📡 检查关键话题:"
        
        topics=("/cmd_vel" "/scan" "/odom_combined" "/map" "/goal_pose" "/plan")
        for topic in "${topics[@]}"; do
            if timeout 2 ros2 topic echo $topic --once >/dev/null 2>&1; then
                echo "   ✅ $topic - 正常"
            else
                echo "   ❌ $topic - 无数据"
            fi
        done
        
        echo ""
        echo "🎯 建议运行诊断节点获取详细信息:"
        echo "python3 src/wheeltec_robot_nav2/scripts/nav_diagnostics.py"
        ;;
        
    5)
        echo "🔄 恢复默认参数..."
        
        if [ -f "src/wheeltec_robot_nav2/param/wheeltec_params/param_mini_diff_backup.yaml" ]; then
            cp src/wheeltec_robot_nav2/param/wheeltec_params/param_mini_diff_backup.yaml \
               src/wheeltec_robot_nav2/param/wheeltec_params/param_mini_diff.yaml
            echo "✅ 已恢复原始参数文件"
        else
            echo "⚠️ 未找到备份文件"
        fi
        ;;
        
    *)
        echo "❌ 无效选择"
        exit 1
        ;;
esac

echo ""
echo "📖 更多帮助信息:"
echo "   • 参数调优指南: https://navigation.ros.org/tuning/index.html"
echo "   • 常见问题: https://navigation.ros.org/troubleshooting/index.html"
echo ""
echo "🆘 如果问题持续存在，请检查:"
echo "   1. 激光雷达数据是否正常"
echo "   2. 里程计数据是否准确"
echo "   3. 地图质量是否良好"
echo "   4. 机器人定位是否准确"
echo "   5. 目标点是否可达"





