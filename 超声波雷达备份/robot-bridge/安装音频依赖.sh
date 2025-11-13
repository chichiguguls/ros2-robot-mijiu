#!/bin/bash
# 安装音频相关依赖

echo "======================================"
echo "  安装音频依赖"
echo "======================================"
echo ""

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "正在安装 PortAudio 库..."
echo ""

# 安装 PortAudio 系统库
echo "1. 安装系统依赖..."
sudo apt-get install -y portaudio19-dev python3-pyaudio

echo ""
echo "2. 重新安装 PyAudio..."
pip3 uninstall -y pyaudio
pip3 install pyaudio

echo ""
echo "======================================"
echo "  验证安装"
echo "======================================"
echo ""

# 测试 PyAudio
echo "测试 PyAudio..."
if python3 -c "import pyaudio; print('✅ PyAudio 导入成功')" 2>/dev/null; then
    echo -e "${GREEN}✅ PyAudio 安装成功${NC}"
else
    echo -e "${YELLOW}⚠️  PyAudio 可能仍有问题${NC}"
    echo "请手动检查错误信息"
fi

echo ""
echo "======================================"
echo "  安装完成"
echo "======================================"
echo ""

echo "下一步："
echo "  1. 重新启动 robot-bridge: python3 app/main.py"
echo "  2. 如果仍有问题，请运行: ldd ~/.local/lib/python3.10/site-packages/pyaudio/_portaudio*.so"

