
### 环境
    python3.10

### 启动方式：
    #### 1.13.177.54 中有ros2 环境，可以运行，该机器上先执行：
    source bridge-venv/bin/activate  进入虚拟环境

    export LD_LIBRARY_PATH=/home/wheeltec/Music/robot-bridge/robot-bridge-master/robot-bridge/third_party/portaudio_install/lib:$LD_LIBRARY_PATH
    export CPATH=/home/wheeltec/Music/robot-bridge/robot-bridge-master/robot-bridge/third_party/portaudio_install/include:$CPATH
    export PORTAUDIO_PATH=/home/wheeltec/Music/robot-bridge/robot-bridge-master/robot-bridge/third_party/portaudio_install
    export CFLAGS="-I$PORTAUDIO_PATH/include"
    export LDFLAGS="-L$PORTAUDIO_PATH/lib"

    pip install -r requirements.txt .   

    #### 根目录下执行：
    python3 app/main.py  或   点击vscode中的 运行与调试 ：对应的配置文件在 .vscode/launch.json，无需更改


### 目录结构
robot-scheduler/
├── adapters/                # 外部依赖适配器
│   ├── mqtt_client.py       # MQTT 封装
│   ├── ros2_client.py       # ROS2 封装
│   └── __init__.py
│
├── app/                     # 核心业务逻辑
│   ├── main.py              # 启动脚本，只做初始化和调度
│   ├── robot.py             # 机器人控制核心类，统一管理动作模块
│   ├── tasks/               # 任务模块，每个动作独立封装
│   │   ├── __init__.py
│   │   ├── move.py          # move 动作
│   │   ├── slam.py          # SLAM 建图动作
│   │   ├── camera.py        # 摄像头动作
│   │   └── speaker.py       # 喇叭动作
│   └── utils/               # 工具函数
│       ├── __init__.py
│       ├── redis_helper.py  # Redis 封装
│       └── mqtt_helper.py   # MQTT 辅助函数
│
├── config/                  # 配置文件
│   └── config.yaml
│
├── tests/                   # 单元测试
│
├── requirements.txt
├── setup.py
└── README.md
