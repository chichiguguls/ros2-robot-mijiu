#!/bin/bash
# E08 详细调试脚本

echo "=========================================="
echo "E08 超声波传感器详细调试"
echo "=========================================="
echo ""

echo "1. 检查串口设备"
echo "---"
ls -la /dev/ultrasonic 2>&1 || echo "❌ /dev/ultrasonic 不存在"
echo ""

echo "2. 停止所有相关进程"
echo "---"
pkill -f e08_ultrasonic_node
sleep 1
echo "✅ 已停止"
echo ""

echo "3. 查看原始串口数据（10秒）"
echo "---"
echo "正在监听串口..."

# 使用 stty 配置串口
stty -F /dev/ultrasonic 9600 cs8 -cstopb -parenb raw

# 发送触发命令并读取响应
for i in {1..10}; do
    echo -n "第${i}次: "
    # 发送 FF FF 00
    echo -ne "\xFF\xFF\x00" > /dev/ultrasonic
    sleep 0.1
    # 读取响应（10字节）
    hexdump -n 10 -v -e '/1 "%02X "' /dev/ultrasonic
    echo ""
    sleep 0.4
done

echo ""
echo "=========================================="
echo "调试完成"
echo "=========================================="
echo ""
echo "数据格式说明："
echo "FF XX XX YY YY ZZ ZZ WW WW SS"
echo "│  │  │  │  │  │  │  │  │  └─ 校验和"
echo "│  └──┴─ 接口1"
echo "│     └──┴─ 接口2"
echo "│        └──┴─ 接口3"
echo "│           └──┴─ 接口4"
echo "└──────────────── 帧头"
echo ""
echo "如果接口1和3都是 FF FD 或 FF FF，说明传感器无数据"

