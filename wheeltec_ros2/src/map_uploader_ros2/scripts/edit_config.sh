#!/bin/bash
# 快速编辑地图上传器配置文件

CONFIG_FILE="$HOME/wheeltec_ros2/src/map_uploader_ros2/config/upload_config.yaml"

echo "======================================"
echo "  地图上传器配置文件编辑器"
echo "======================================"
echo ""
echo "配置文件路径: $CONFIG_FILE"
echo ""

# 检查配置文件是否存在
if [ ! -f "$CONFIG_FILE" ]; then
    echo "❌ 错误：配置文件不存在！"
    echo "请检查路径是否正确。"
    exit 1
fi

# 显示当前机器人ID
echo "当前配置："
echo "----------"
grep -A 1 "机器人ID配置" "$CONFIG_FILE" | tail -1
echo ""

# 询问是否编辑
read -p "是否要编辑配置文件？(y/n): " answer

if [ "$answer" = "y" ] || [ "$answer" = "Y" ]; then
    nano "$CONFIG_FILE"
    
    echo ""
    echo "✅ 配置文件已更新！"
    echo ""
    echo "下一步操作："
    echo "1. 重新编译包："
    echo "   cd ~/wheeltec_ros2"
    echo "   colcon build --packages-select map_uploader_ros2"
    echo "   source install/setup.bash"
    echo ""
    echo "2. 启动节点："
    echo "   ros2 launch map_uploader_ros2 simple_map_uploader.launch.py"
else
    echo "已取消编辑。"
fi


