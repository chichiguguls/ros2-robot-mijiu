#!/bin/bash

# USB2设备权限自动修复脚本 - 设置为777权限

echo "=== USB2设备权限修复脚本 ==="

# 检查当前权限
echo "修复前的权限状态:"
ls -la /dev/ttyCH343USB2 2>/dev/null || echo "设备 /dev/ttyCH343USB2 不存在"

# 立即修复权限
if [ -e "/dev/ttyCH343USB2" ]; then
    echo "正在修复 /dev/ttyCH343USB2 权限为777..."
    sudo chmod 777 /dev/ttyCH343USB2
    echo "✓ 立即修复完成"
else
    echo "⚠️ 设备当前不存在，将创建永久规则"
fi

# 创建永久udev规则
RULES_FILE="/etc/udev/rules.d/99-fix-ttyCH343USB2.rules"

echo "创建永久udev规则..."
sudo tee "$RULES_FILE" << 'EOF'
# 专门修复ttyCH343USB2权限为777
# 当设备插入时自动应用

# 方法1：根据设备名称
ACTION=="add", KERNEL=="ttyCH343USB2", MODE="0777", GROUP="dialout"

# 方法2：根据设备属性（备用）
SUBSYSTEM=="tty", ATTRS{idVendor}=="1a86", ATTRS{idProduct}=="55d4", KERNELS=="*", KERNEL=="ttyCH343USB2", MODE="0777", GROUP="dialout"

# 方法3：根据主次设备号（备用）
SUBSYSTEM=="tty", MAJOR=="170", MINOR=="2", MODE="0777", GROUP="dialout"
EOF

echo "✓ udev规则已创建: $RULES_FILE"

# 重新加载udev规则
echo "重新加载udev规则..."
sudo udevadm control --reload-rules
sudo udevadm trigger --subsystem-match=tty

# 等待一下让udev规则生效
sleep 1

# 如果设备存在但权限仍不对，强制修复
if [ -e "/dev/ttyCH343USB2" ]; then
    CURRENT_PERM=$(stat -c "%a" /dev/ttyCH343USB2)
    if [ "$CURRENT_PERM" != "777" ]; then
        echo "udev规则未立即生效，强制修复..."
        sudo chmod 777 /dev/ttyCH343USB2
    fi
fi

# 验证结果
echo -e "\n修复后的权限状态:"
if [ -e "/dev/ttyCH343USB2" ]; then
    ls -la /dev/ttyCH343USB2
    PERM=$(stat -c "%a" /dev/ttyCH343USB2)
    if [ "$PERM" = "777" ]; then
        echo "✅ 权限修复成功！当前权限: $PERM"
    else
        echo "⚠️ 权限修复可能未完全生效，当前权限: $PERM"
        echo "建议重新插拔USB设备或重启系统"
    fi
else
    echo "设备当前不存在，但永久规则已设置"
    echo "下次插入USB设备时将自动应用777权限"
fi

# 测试访问权限
echo -e "\n测试设备访问..."
if [ -e "/dev/ttyCH343USB2" ]; then
    if [ -r "/dev/ttyCH343USB2" ] && [ -w "/dev/ttyCH343USB2" ]; then
        echo "✅ 设备可读写访问正常"
    else
        echo "❌ 设备访问仍有问题"
    fi
fi

echo -e "\n=== 修复完成 ==="
echo "如果权限仍未生效，请执行以下操作之一："
echo "1. 重新插拔USB设备"
echo "2. 重启系统"
echo "3. 手动执行: sudo chmod 777 /dev/ttyCH343USB2"


