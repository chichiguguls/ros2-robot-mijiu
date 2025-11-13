#!/bin/bash

# 全向轮机器人导航问题快速修复脚本
# Quick fix script for Omni robot navigation issues

echo "🔧 全向轮机器人导航问题快速修复工具"
echo "======================================="

# 检查是否在正确的目录
if [ ! -f "src/wheeltec_robot_nav2/param/wheeltec_params/param_senior_omni.yaml" ]; then
    echo "❌ 错误: 请在ROS2工作空间根目录运行此脚本"
    exit 1
fi

echo "🤖 检测到的机器人类型: 全向轮机器人 (Omni Robot)"
echo "🔍 检测到的问题: 控制器频率问题和MPPI计算负载过重"
echo ""

echo "全向轮机器人的特殊挑战:"
echo "• 3自由度运动 (x, y, θ) 计算复杂度更高"
echo "• MPPI控制器需要考虑横向运动"
echo "• 批次大小2000对全向轮来说过大"
echo "• 20Hz控制频率对复杂计算来说过高"
echo ""

echo "请选择修复方案:"
echo "1. 使用全向轮优化参数 (强烈推荐)"
echo "2. 临时降低控制频率"
echo "3. 检查系统资源使用情况"
echo "4. 运行全向轮专用诊断"
echo "5. 恢复原始参数"
echo ""
read -p "请输入选择 (1-5): " choice

case $choice in
    1)
        echo "🚀 应用全向轮优化参数配置..."
        
        # 备份原始文件
        if [ ! -f "src/wheeltec_robot_nav2/param/wheeltec_params/param_senior_omni_backup.yaml" ]; then
            cp src/wheeltec_robot_nav2/param/wheeltec_params/param_senior_omni.yaml \
               src/wheeltec_robot_nav2/param/wheeltec_params/param_senior_omni_backup.yaml
            echo "✅ 已备份原始参数文件"
        fi
        
        echo "📝 全向轮专用优化内容:"
        echo "   • 控制器频率: 20Hz → 8Hz (更适合全向轮)"
        echo "   • MPPI批次大小: 2000 → 1000 (减少50%计算量)"
        echo "   • 时间步数: 56 → 32 (减少43%计算量)"
        echo "   • 最大速度: vx=0.5→0.35, vy=0.5→0.35, wz=2.0→1.2"
        echo "   • 代价地图更新频率大幅降低"
        echo "   • 评估器权重全面优化"
        echo "   • 航点等待时间: 200ms → 1500ms"
        echo ""
        
        echo "🔄 使用全向轮优化参数启动导航..."
        echo "请运行以下命令:"
        echo "ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py \\"
        echo "    params:=src/wheeltec_robot_nav2/param/wheeltec_params/param_senior_omni_optimized.yaml"
        echo ""
        echo "🎯 多点导航建议:"
        echo "   1. 逐个设置路径点，不要一次设置5个"
        echo "   2. 每个点之间等待1.5秒"
        echo "   3. 确保路径点都在开阔区域"
        echo "   4. 避免设置过于靠近障碍物的点"
        ;;
        
    2)
        echo "⚡ 临时降低控制频率..."
        
        # 创建临时配置
        echo "创建临时低频率配置..."
        sed 's/controller_frequency: 20.0/controller_frequency: 10.0/' \
            src/wheeltec_robot_nav2/param/wheeltec_params/param_senior_omni.yaml > \
            /tmp/param_senior_omni_temp.yaml
        
        echo "✅ 临时配置已创建"
        echo "请使用以下命令启动:"
        echo "ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py \\"
        echo "    params:=/tmp/param_senior_omni_temp.yaml"
        ;;
        
    3)
        echo "📊 检查系统资源..."
        
        # CPU使用率
        echo "正在检查CPU使用率..."
        cpu_usage=$(top -bn1 | grep "Cpu(s)" | sed "s/.*, *\([0-9.]*\)%* id.*/\1/" | awk '{print 100 - $1}')
        echo "CPU使用率: ${cpu_usage}%"
        
        # 内存使用率
        mem_usage=$(free | grep Mem | awk '{printf("%.1f", $3/$2 * 100.0)}')
        echo "内存使用率: ${mem_usage}%"
        
        # 检查ROS2进程资源占用
        echo ""
        echo "🔍 ROS2导航进程资源占用 (Top 10):"
        ps aux --sort=-%cpu | grep -E "(nav2|controller_server|planner_server|bt_navigator|mppi)" | grep -v grep | head -10
        
        echo ""
        echo "💡 全向轮机器人资源建议:"
        if (( $(echo "$cpu_usage > 70" | bc -l) )); then
            echo "   ⚠️ CPU使用率过高 (${cpu_usage}%)"
            echo "   • 全向轮MPPI控制器CPU密集，建议使用优化参数"
            echo "   • 考虑关闭不必要的后台程序"
            echo "   • 降低控制频率到8Hz或更低"
        fi
        
        if (( $(echo "$mem_usage > 80" | bc -l) )); then
            echo "   ⚠️ 内存使用率过高 (${mem_usage}%)"
            echo "   • 减少MPPI批次大小"
            echo "   • 考虑重启系统释放内存"
        fi
        ;;
        
    4)
        echo "🔍 运行全向轮专用诊断..."
        
        # 检查ROS2环境
        if [ -z "$ROS_DISTRO" ]; then
            echo "❌ ROS2环境未设置"
            exit 1
        fi
        
        echo "✅ ROS2环境: $ROS_DISTRO"
        
        # 检查全向轮特有话题
        echo ""
        echo "📡 检查全向轮机器人关键话题:"
        
        topics=("/cmd_vel" "/scan" "/odom_combined" "/map" "/goal_pose" "/plan")
        for topic in "${topics[@]}"; do
            if timeout 3 ros2 topic echo $topic --once >/dev/null 2>&1; then
                echo "   ✅ $topic - 正常"
            else
                echo "   ❌ $topic - 无数据或超时"
            fi
        done
        
        echo ""
        echo "🎮 检查全向轮运动能力:"
        echo "发布测试指令检查全向轮运动..."
        
        # 测试前进
        echo "测试前进运动..."
        timeout 2 ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist \
            "{linear: {x: 0.1, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}" >/dev/null 2>&1
        
        # 测试横向移动 (全向轮特有)
        echo "测试横向运动..."
        timeout 2 ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist \
            "{linear: {x: 0.0, y: 0.1, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}" >/dev/null 2>&1
        
        # 测试旋转
        echo "测试旋转运动..."
        timeout 2 ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist \
            "{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.2}}" >/dev/null 2>&1
        
        # 停止
        echo "停止运动..."
        timeout 1 ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist \
            "{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}" >/dev/null 2>&1
        
        echo "✅ 全向轮运动测试完成"
        ;;
        
    5)
        echo "🔄 恢复原始参数..."
        
        if [ -f "src/wheeltec_robot_nav2/param/wheeltec_params/param_senior_omni_backup.yaml" ]; then
            cp src/wheeltec_robot_nav2/param/wheeltec_params/param_senior_omni_backup.yaml \
               src/wheeltec_robot_nav2/param/wheeltec_params/param_senior_omni.yaml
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
echo "🤖 全向轮机器人特殊说明:"
echo "   • 全向轮可以进行任意方向移动，但计算复杂度更高"
echo "   • 建议使用较低的控制频率 (8-12Hz)"
echo "   • 多点导航时建议增加点间等待时间"
echo "   • 在狭窄空间中要特别小心设置路径点"
echo ""
echo "📖 更多帮助信息:"
echo "   • MPPI控制器文档: https://docs.nav2.org/configuration/packages/configuring-mppic.html"
echo "   • 全向轮调优指南: https://navigation.ros.org/tuning/index.html"
echo ""
echo "🆘 如果问题持续存在，请检查:"
echo "   1. 全向轮驱动是否正常 (特别是横向运动)"
echo "   2. 里程计是否准确 (3自由度)"
echo "   3. 机器人足迹参数是否正确"
echo "   4. 系统计算资源是否充足"
echo "   5. 路径点设置是否合理"





