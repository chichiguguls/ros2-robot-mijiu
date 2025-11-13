#!/bin/bash
# 测试召唤功能脚本

echo "======================================"
echo "  小车召唤功能测试"
echo "======================================"
echo ""

# 检查ROS2环境
if [ -z "$ROS_DISTRO" ]; then
    echo "⚠️  ROS2环境未加载，正在加载..."
    source /opt/ros/humble/setup.bash
    source ~/wheeltec_ros2/install/setup.bash
fi

echo "✅ ROS2环境已加载"
echo ""

# 菜单
echo "请选择测试选项："
echo "1. 查看所有话题"
echo "2. 测试DOA角度发布"
echo "3. 手动发布召唤命令"
echo "4. 查看里程计"
echo "5. 查看导航状态"
echo "6. 完整测试流程"
echo "7. 查看摄像头图像"
echo "8. 测试混合定位"
echo ""

read -p "请输入选项 (1-8): " choice

case $choice in
    1)
        echo "查看所有话题..."
        ros2 topic list
        ;;
    2)
        echo "测试DOA角度发布..."
        echo "发布角度: 45°"
        ros2 topic pub /awake_angle std_msgs/UInt32 "{data: 45}" --once
        echo "✅ 已发布DOA角度"
        ;;
    3)
        echo "手动发布召唤命令..."
        echo "发布语音命令: '过来一下'"
        ros2 topic pub /voice_words std_msgs/String '{data: "{\"msg\":\"过来一下\",\"isFinal\":true,\"robotId\":\"test\"}"}' --once
        echo "✅ 已发布召唤命令"
        ;;
    4)
        echo "查看里程计（按Ctrl+C停止）..."
        ros2 topic echo /odom
        ;;
    5)
        echo "查看导航状态..."
        ros2 action list
        ;;
    6)
        echo "执行完整测试流程..."
        echo ""
        echo "步骤1: 发布DOA角度 (90°)"
        ros2 topic pub /awake_angle std_msgs/UInt32 "{data: 90}" --once
        sleep 1
        
        echo "步骤2: 发布召唤命令"
        ros2 topic pub /voice_words std_msgs/String '{data: "{\"msg\":\"过来\",\"isFinal\":true,\"robotId\":\"test\"}"}' --once
        sleep 2
        
        echo "步骤3: 查看节点日志"
        ros2 node info /voice_main_node
        
        echo ""
        echo "✅ 测试完成！请查看机器人是否开始移动。"
        ;;
    7)
        echo "查看摄像头图像..."
        echo "按Ctrl+C停止查看"
        ros2 topic hz /wheeltec/camera/image_raw
        ;;
    8)
        echo "测试混合定位..."
        echo ""
        echo "步骤1: 检查摄像头"
        ros2 topic list | grep camera
        
        echo ""
        echo "步骤2: 发布DOA角度 (45°)"
        ros2 topic pub /awake_angle std_msgs/UInt32 "{data: 45}" --once
        sleep 1
        
        echo "步骤3: 发布召唤命令（触发混合定位）"
        ros2 topic pub /voice_words std_msgs/String \
          '{data: "{\"msg\":\"过来\",\"isFinal\":true,\"robotId\":\"test\"}"}' \
          --once
        
        echo ""
        echo "✅ 测试完成！请查看日志中的定位信息："
        echo "   - 🎤 声源定位"
        echo "   - 📹 视觉定位"
        echo "   - 🔀 融合结果"
        ;;
    *)
        echo "❌ 无效选项"
        ;;
esac

