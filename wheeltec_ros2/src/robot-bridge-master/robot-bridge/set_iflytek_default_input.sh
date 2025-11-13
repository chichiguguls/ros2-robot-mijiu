#!/bin/bash
set -e

# 1️⃣ 重启 PulseAudio
echo ">>> 检查 PulseAudio 是否运行..."
if pulseaudio --check 2>/dev/null; then
    echo ">>> PulseAudio 已在运行，先杀掉..."
    pulseaudio -k
    sleep 1
fi

echo ">>> 启动 PulseAudio..."
pulseaudio --start

# 等待 PulseAudio 完全就绪
TRIES=0
MAX_TRIES=10
until pactl info >/dev/null 2>&1 || [ $TRIES -ge $MAX_TRIES ]; do
    echo ">>> 等待 PulseAudio 启动中..."
    sleep 0.5
    TRIES=$((TRIES+1))
done

if [ $TRIES -ge $MAX_TRIES ]; then
    echo "❌ PulseAudio 启动失败"
    exit 1
fi
echo "✅ PulseAudio 已启动成功"

# 2️⃣ 可选：卸载旧的 AEC 模块
pactl unload-module module-echo-cancel 2>/dev/null || true

# 3️⃣ 自动检测输入/输出设备
TRIES=0
until MIC_SOURCE=$(pactl list short sources | grep -i "iflytek" | grep -v "monitor" | awk '{print $2}' | head -n 1) && [ -n "$MIC_SOURCE" ] || [ $TRIES -ge $MAX_TRIES ]; do
    echo ">>> 等待 iflytek 麦克风..."
    sleep 0.5
    TRIES=$((TRIES+1))
done

TRIES=0
until SPEAKER_SINK=$(pactl list short sinks | grep -i "C-Media" | awk '{print $2}' | head -n 1) && [ -n "$SPEAKER_SINK" ] || [ $TRIES -ge $MAX_TRIES ]; do
    echo ">>> 等待 C-Media 扬声器..."
    sleep 0.5
    TRIES=$((TRIES+1))
done

if [[ -z "$MIC_SOURCE" ]]; then
    echo "❌ 未找到 iflytek 麦克风设备"
    exit 1
fi

if [[ -z "$SPEAKER_SINK" ]]; then
    echo "❌ 未找到 C-Media 扬声器设备"
    exit 1
fi

echo "✅ 检测到麦克风源: $MIC_SOURCE"
echo "✅ 检测到扬声器设备: $SPEAKER_SINK"

# 4️⃣ 加载 AEC 模块
MODULE_ID=$(pactl load-module module-echo-cancel \
    source_master=$MIC_SOURCE \
    sink_master=$SPEAKER_SINK \
    source_name=mic_aec \
    sink_name=speaker_aec \
    aec_method=webrtc \
    rate=16000)

echo "✅ AEC 模块已加载 (ID=$MODULE_ID)"

# 5️⃣ 设置默认设备
pactl set-default-source mic_aec
pactl set-default-sink speaker_aec

echo "✅ 默认输入/输出已切换到 AEC 通道。"
