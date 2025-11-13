#!/bin/bash

echo "🔧 手动更新超声波雷达配置"
echo "================================"

CONFIG_FILE="$HOME/.wheeltec_ultrasonic_ports.json"

echo "📋 当前配置文件: $CONFIG_FILE"

# 显示当前配置
if [ -f "$CONFIG_FILE" ]; then
    echo "当前配置内容:"
    cat "$CONFIG_FILE"
    echo ""
else
    echo "⚠️ 配置文件不存在，将创建新文件"
fi

# 创建新配置
echo "📝 创建新配置..."
cat > "$CONFIG_FILE" << 'EOF'
{
  "front": "/dev/ttyCH343USB1",
  "back": "/dev/ttyCH343USB3"
}
EOF

echo "✅ 配置已更新！"
echo ""
echo "📋 新配置内容:"
cat "$CONFIG_FILE"

echo ""
echo "🎯 配置说明:"
echo "前方传感器: /dev/ttyCH343USB1"
echo "后方传感器: /dev/ttyCH343USB3"

echo ""
echo "💡 验证配置:"
echo "ls -la /dev/ttyCH343USB1 /dev/ttyCH343USB3"

