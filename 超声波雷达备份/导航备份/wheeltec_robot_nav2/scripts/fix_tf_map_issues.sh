#!/bin/bash

# TF变换和地图问题诊断修复脚本
# TF Transform and Map Issues Diagnostic & Fix Script

echo "🔍 TF变换和地图问题诊断工具"
echo "================================="

# 检查ROS2环境
if [ -z "$ROS_DISTRO" ]; then
    echo "❌ 错误: ROS2环境未设置"
    echo "请运行: source /opt/ros/humble/setup.bash"
    exit 1
fi

echo "✅ ROS2环境: $ROS_DISTRO"
echo ""

echo "🔍 步骤1: 检查关键话题状态"
echo "--------------------------------"

# 检查关键话题
topics=("/map" "/tf" "/tf_static" "/amcl_pose" "/odom_combined" "/scan")
missing_topics=()

for topic in "${topics[@]}"; do
    if timeout 3 ros2 topic list | grep -q "^${topic}$"; then
        echo "   ✅ $topic - 存在"
        
        # 检查话题是否有数据
        if timeout 2 ros2 topic echo $topic --once >/dev/null 2>&1; then
            echo "      📡 有数据"
        else
            echo "      ⚠️ 无数据"
            missing_topics+=("$topic")
        fi
    else
        echo "   ❌ $topic - 不存在"
        missing_topics+=("$topic")
    fi
done

echo ""
echo "🔍 步骤2: 检查TF变换链"
echo "--------------------------------"

# 检查TF变换
echo "检查关键TF变换..."
transforms=("map->odom" "odom->base_footprint" "base_footprint->laser")

for transform in "${transforms[@]}"; do
    IFS='->' read -r source target <<< "$transform"
    
    if timeout 3 ros2 run tf2_ros tf2_echo $source $target >/dev/null 2>&1; then
        echo "   ✅ $transform - 正常"
    else
        echo "   ❌ $transform - 失败"
    fi
done

echo ""
echo "🔍 步骤3: 检查导航节点状态"
echo "--------------------------------"

# 检查导航相关节点
nav_nodes=("amcl" "map_server" "controller_server" "planner_server" "bt_navigator")

for node in "${nav_nodes[@]}"; do
    if ros2 node list | grep -q "$node"; then
        echo "   ✅ $node - 运行中"
    else
        echo "   ❌ $node - 未运行"
    fi
done

echo ""
echo "🔍 步骤4: 检查地图文件"
echo "--------------------------------"

# 查找地图文件
map_files=$(find . -name "*.yaml" -path "*/map/*" 2>/dev/null)
if [ -n "$map_files" ]; then
    echo "   ✅ 找到地图文件:"
    echo "$map_files" | while read -r file; do
        echo "      📄 $file"
        
        # 检查对应的pgm文件
        pgm_file="${file%.*}.pgm"
        if [ -f "$pgm_file" ]; then
            echo "         ✅ 对应的pgm文件存在"
        else
            echo "         ❌ 对应的pgm文件缺失"
        fi
    done
else
    echo "   ❌ 未找到地图文件"
fi

echo ""
echo "🔧 修复建议和解决方案"
echo "================================="

# 根据检测结果提供解决方案
if [[ " ${missing_topics[@]} " =~ " /map " ]]; then
    echo "🗺️ 地图问题修复:"
    echo "   1. 检查地图服务器是否启动:"
    echo "      ros2 run nav2_map_server map_server --ros-args -p yaml_filename:=path/to/your/map.yaml"
    echo ""
    echo "   2. 或者重新启动完整的导航系统:"
    echo "      ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py"
    echo ""
fi

if [[ " ${missing_topics[@]} " =~ " /tf " ]] || [[ " ${missing_topics[@]} " =~ " /amcl_pose " ]]; then
    echo "🔄 TF变换链修复:"
    echo "   1. 启动机器人基础驱动 (提供odom->base_footprint):"
    echo "      ros2 launch turn_on_wheeltec_robot turn_on_wheeltec_robot.launch.py"
    echo ""
    echo "   2. 启动AMCL定位 (提供map->odom):"
    echo "      ros2 run nav2_amcl amcl --ros-args --params-file your_params.yaml"
    echo ""
fi

if [[ " ${missing_topics[@]} " =~ " /scan " ]]; then
    echo "📡 激光雷达修复:"
    echo "   1. 启动激光雷达驱动:"
    echo "      ros2 launch turn_on_wheeltec_robot wheeltec_lidar.launch.py"
    echo ""
fi

echo "🚀 推荐的完整启动顺序"
echo "================================="
echo "按以下顺序启动各个组件:"
echo ""
echo "终端1 - 机器人基础驱动:"
echo "ros2 launch turn_on_wheeltec_robot turn_on_wheeltec_robot.launch.py"
echo ""
echo "终端2 - 激光雷达:"
echo "ros2 launch turn_on_wheeltec_robot wheeltec_lidar.launch.py"
echo ""
echo "终端3 - 导航系统 (等待2-3秒后启动):"
echo "ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py"
echo ""
echo "终端4 - RViz可视化:"
echo "rviz2 -d \$(ros2 pkg prefix wheeltec_nav2)/share/wheeltec_nav2/rviz/wheeltec.rviz"
echo ""

echo "⚠️ 重要提示"
echo "================================="
echo "1. 确保按顺序启动，等待每个步骤完全启动后再进行下一步"
echo "2. 在RViz中使用 '2D Pose Estimate' 设置机器人初始位置"
echo "3. 确保地图文件路径正确且文件存在"
echo "4. 如果问题持续，可能需要重新建图或检查硬件连接"
echo ""

echo "🔧 快速修复命令"
echo "================================="
echo "如果只是想快速重启导航系统:"
echo ""
echo "# 停止所有导航进程"
echo "pkill -f 'nav2\\|amcl\\|map_server\\|controller\\|planner'"
echo ""
echo "# 等待3秒"
echo "sleep 3"
echo ""
echo "# 重新启动导航"
echo "ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py"





