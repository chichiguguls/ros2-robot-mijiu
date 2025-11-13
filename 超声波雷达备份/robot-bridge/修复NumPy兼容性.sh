#!/bin/bash
# 修复 NumPy 2.0 兼容性问题

echo "======================================"
echo "  修复 NumPy 兼容性问题"
echo "======================================"
echo ""

echo "问题: cv_bridge 不兼容 NumPy 2.0"
echo "解决: 降级到 NumPy 1.x"
echo ""

# 检查当前 NumPy 版本
current_version=$(python3 -c "import numpy; print(numpy.__version__)" 2>/dev/null)
echo "当前 NumPy 版本: $current_version"
echo ""

# 卸载 NumPy 2.x
echo "卸载 NumPy..."
pip3 uninstall -y numpy

# 安装 NumPy 1.24.3 (稳定版本，兼容 cv_bridge)
echo ""
echo "安装 NumPy 1.24.3..."
pip3 install "numpy<2.0" --upgrade

# 验证安装
echo ""
echo "======================================"
echo "  验证安装"
echo "======================================"
echo ""

new_version=$(python3 -c "import numpy; print(numpy.__version__)" 2>/dev/null)
echo "新的 NumPy 版本: $new_version"

echo ""
echo "测试 cv_bridge..."
if python3 -c "from cv_bridge import CvBridge; print('✅ cv_bridge OK')" 2>/dev/null; then
    echo "✅ 修复成功！"
else
    echo "❌ cv_bridge 仍有问题"
    echo ""
    echo "尝试重新安装 cv_bridge:"
    echo "  sudo apt-get install --reinstall ros-humble-cv-bridge"
fi

echo ""
echo "======================================"
echo "  完成"
echo "======================================"
echo ""

echo "下一步:"
echo "  重新启动 robot-bridge: ./startup.sh"

