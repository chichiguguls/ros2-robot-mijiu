#!/bin/bash

echo "🔧 永久修复CH343 USB串口权限"
echo "================================"

# 临时修复所有CH343端口权限
echo "⚡ 临时修复权限..."
sudo chmod 666 /dev/ttyCH343USB*

echo "📋 修复后权限状态:"
ls -la /dev/ttyCH343USB*

# 创建永久udev规则
echo ""
echo "📝 创建永久udev规则..."

# 备份现有规则（如果存在）
if [ -f /etc/udev/rules.d/99-ch343-ultrasonic.rules ]; then
    sudo cp /etc/udev/rules.d/99-ch343-ultrasonic.rules /etc/udev/rules.d/99-ch343-ultrasonic.rules.backup
    echo "✅ 备份现有规则到 99-ch343-ultrasonic.rules.backup"
fi

# 创建新的udev规则
sudo tee /etc/udev/rules.d/99-ch343-ultrasonic.rules > /dev/null << 'EOF'
# CH343 USB串口设备权限规则 - 永久修复
# 匹配CH343芯片的USB串口设备
SUBSYSTEM=="tty", ATTRS{idVendor}=="1a86", ATTRS{idProduct}=="55d4", MODE="0666", GROUP="dialout", SYMLINK+="ultrasonic_%n"

# 通用CH343USB端口规则
KERNEL=="ttyCH343USB*", MODE="0666", GROUP="dialout"

# 特定端口规则（确保所有端口都有正确权限）
KERNEL=="ttyCH343USB0", MODE="0666", GROUP="dialout"
KERNEL=="ttyCH343USB1", MODE="0666", GROUP="dialout"
KERNEL=="ttyCH343USB2", MODE="0666", GROUP="dialout"
KERNEL=="ttyCH343USB3", MODE="0666", GROUP="dialout"
KERNEL=="ttyCH343USB4", MODE="0666", GROUP="dialout"
KERNEL=="ttyCH343USB5", MODE="0666", GROUP="dialout"
EOF

echo "✅ udev规则已创建: /etc/udev/rules.d/99-ch343-ultrasonic.rules"

# 显示创建的规则内容
echo ""
echo "📄 规则内容:"
cat /etc/udev/rules.d/99-ch343-ultrasonic.rules

# 重新加载udev规则
echo ""
echo "🔄 重新加载udev规则..."
sudo udevadm control --reload-rules
sudo udevadm trigger --subsystem-match=tty

# 等待设备重新加载
echo "⏳ 等待设备重新加载..."
sleep 2

echo ""
echo "✅ 永久修复完成！"
echo ""
echo "📋 最终权限状态:"
ls -la /dev/ttyCH343USB*

echo ""
echo "🎯 测试建议:"
echo "1. 运行: python3 check_ultrasonic_ports.py"
echo "2. 如果仍有问题，重新插拔USB设备"
echo "3. 重启系统确保规则完全生效"

echo ""
echo "💡 验证udev规则:"
echo "sudo udevadm test /sys/class/tty/ttyCH343USB3"

