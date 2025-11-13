#!/bin/bash
# 安装视觉检测依赖

echo "======================================"
echo "  安装视觉检测依赖"
echo "======================================"
echo ""

# 检查Python版本
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python版本: $python_version"
echo ""

# 激活虚拟环境（如果存在）
if [ -d "bridge-venv" ]; then
    echo "激活虚拟环境..."
    source bridge-venv/bin/activate
fi

echo "安装依赖包..."
echo ""

# 安装基础依赖
echo "1. 安装opencv-python..."
pip3 install opencv-python

echo ""
echo "2. 安装cv-bridge..."
pip3 install opencv-python-headless

echo ""
echo "3. 安装ultralytics (YOLO)..."
pip3 install ultralytics

echo ""
echo "4. 安装其他依赖..."
pip3 install numpy pillow

echo ""
echo "======================================"
echo "  依赖安装完成"
echo "======================================"
echo ""

# 测试安装
echo "测试YOLO安装..."
python3 -c "from ultralytics import YOLO; print('✅ YOLO导入成功')" 2>&1

echo ""
echo "测试OpenCV安装..."
python3 -c "import cv2; print('✅ OpenCV导入成功')" 2>&1

echo ""
echo "======================================"
echo "  安装验证"
echo "======================================"
echo ""
echo "已安装的包："
pip3 list | grep -E "ultralytics|opencv|numpy"

echo ""
echo "✅ 安装完成！"
echo ""
echo "下一步："
echo "1. 启动robot-bridge: python3 app/main.py"
echo "2. 测试召唤功能: ./test_summon.sh"



