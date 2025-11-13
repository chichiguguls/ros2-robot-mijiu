#!/bin/bash
set -e  # 出错就退出

BASE_DIR="/home/wheeltec/Music/robot-bridge/robot-bridge-master/robot-bridge"
PORTAUDIO_PATH="$BASE_DIR/third_party/portaudio_install"

# 1. 设置环境变量
export LD_LIBRARY_PATH="$PORTAUDIO_PATH/lib:$LD_LIBRARY_PATH"
export CPATH="$PORTAUDIO_PATH/include:$CPATH"
export PORTAUDIO_PATH="$PORTAUDIO_PATH"
export CFLAGS="-I$PORTAUDIO_PATH/include"
export LDFLAGS="-L$PORTAUDIO_PATH/lib"
export PYTHONPATH="$BASE_DIR:$PYTHONPATH"

# 2. 进入项目目录
cd "$BASE_DIR"

# 3. 设置默认输入设备
bash "$BASE_DIR/set_iflytek_default_input.sh" &

# 4. 自动安装依赖（只在缺少包时）
echo "[INFO] Installing Python dependencies..."
pip install -r requirements.txt --no-cache-dir || true

# 5. 启动主程序
echo "[INFO] Starting robot-bridge..."
exec python3 app/main.py
