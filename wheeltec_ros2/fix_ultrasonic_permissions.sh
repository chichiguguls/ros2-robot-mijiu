#!/bin/bash

echo "🔧 修复超声波雷达串口权限"
echo "================================"

# 检查当前权限
echo "📋 当前CH343端口状态:"
ls -la /dev/ttyCH343USB* 2>/dev/null || echo "❌ 未找到CH343USB端口"

echo ""
echo "🔧 修复权限..."

# 方法1: 临时修复权限
sudo chmod 666 /dev/ttyCH343USB* 2>/dev/null

# 方法2: 添加用户到dialout组
echo "👤 添加当前用户到dialout组..."
sudo usermod -a -G dialout $USER

# 方法3: 创建udev规则（永久解决）
echo "📝 创建udev规则..."
sudo tee /etc/udev/rules.d/99-ch343-ultrasonic.rules > /dev/null << 'EOF'
# CH343 USB串口设备权限规则
SUBSYSTEM=="tty", ATTRS{idVendor}=="1a86", ATTRS{idProduct}=="55d4", MODE="0666", GROUP="dialout"

# 特定设备规则
KERNEL=="ttyCH343USB*", MODE="0666", GROUP="dialout"
EOF

# 重新加载udev规则
echo "🔄 重新加载udev规则..."
sudo udevadm control --reload-rules
sudo udevadm trigger

echo ""
echo "✅ 权限修复完成！"
echo ""
echo "📋 修复后状态:"
ls -la /dev/ttyCH343USB* 2>/dev/null || echo "❌ 未找到CH343USB端口"

echo ""
echo "💡 如果问题仍然存在:"
echo "1. 重新插拔USB设备"
echo "2. 重启系统使组权限生效"
echo "3. 检查USB线缆和硬件连接"
echo "4. 运行: python3 check_ultrasonic_ports.py"

