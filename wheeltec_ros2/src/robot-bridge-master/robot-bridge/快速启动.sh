#!/bin/bash
# 快速启动脚本 - 适用于 /home/wheeltec/wheeltec_ros2/src 目录结构

echo "======================================"
echo "  小车召唤功能 - 快速启动"
echo "======================================"
echo ""

# 设置工作目录
BRIDGE_DIR="/home/wheeltec/Music/robot-bridge/robot-bridge-master/robot-bridge"

# 检查目录是否存在
if [ ! -d "$BRIDGE_DIR" ]; then
    echo "❌ 错误: 找不到robot-bridge目录"
    echo "   期望路径: $BRIDGE_DIR"
    echo ""
    echo "请确认你的目录结构正确"
    exit 1
fi

cd "$BRIDGE_DIR" || exit 1

echo "当前工作目录: $(pwd)"
echo ""

# 检查依赖是否已安装
echo "检查依赖..."

# 检查 PyAudio
echo -n "检查 PyAudio... "
if python3 -c "import pyaudio" 2>/dev/null; then
    echo "✅"
else
    echo "❌"
    echo ""
    echo "⚠️  PyAudio 未正确安装"
    read -p "是否现在安装音频依赖？(y/n): " install_audio
    if [ "$install_audio" = "y" ] || [ "$install_audio" = "Y" ]; then
        echo "开始安装音频依赖..."
        chmod +x 安装音频依赖.sh
        ./安装音频依赖.sh
    else
        echo "跳过音频依赖安装"
        echo "警告: 程序可能无法启动"
    fi
fi

# 检查 YOLO
echo -n "检查 YOLO... "
if python3 -c "from ultralytics import YOLO" 2>/dev/null; then
    echo "✅"
else
    echo "❌"
    echo ""
    echo "⚠️  YOLO未安装"
    read -p "是否现在安装视觉依赖？(y/n): " install_deps
    if [ "$install_deps" = "y" ] || [ "$install_deps" = "Y" ]; then
        echo "开始安装视觉依赖..."
        chmod +x install_vision_deps.sh
        ./install_vision_deps.sh
    else
        echo "跳过视觉依赖安装"
        echo "注意: 视觉检测将不可用，系统会自动降级到纯DOA模式"
    fi
fi

echo ""
echo "======================================"
echo "  启动robot-bridge"
echo "======================================"
echo ""

# 激活虚拟环境（如果存在）
if [ -d "bridge-venv" ]; then
    echo "激活虚拟环境..."
    source bridge-venv/bin/activate
fi

# 启动主程序
echo "启动主程序..."
echo ""
echo "按 Ctrl+C 停止程序"
echo ""

python3 app/main.py



