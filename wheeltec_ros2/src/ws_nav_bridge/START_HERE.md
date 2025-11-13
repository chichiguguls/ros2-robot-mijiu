# 🎉 WebSocket导航桥接节点 - 从这里开始

## ✅ 项目已完成！

您的**WebSocket导航桥接节点**已经全部开发完成，可以立即使用！

---

## 🚀 快速开始（3步）

### 1️⃣ 安装依赖

**Windows:**
```cmd
cd D:\ros2机器人\wheeltec_ros2\src\ws_nav_bridge\scripts
install_dependencies.bat
```

**Linux/Mac:**
```bash
cd ~/wheeltec_ros2/src/ws_nav_bridge/scripts
chmod +x install_dependencies.sh
./install_dependencies.sh
```

### 2️⃣ 编译项目

```bash
cd ~/wheeltec_ros2  # Windows: cd D:\ros2机器人\wheeltec_ros2
colcon build --packages-select ws_nav_bridge
source install/setup.bash  # Windows: call install\setup.bat
```

### 3️⃣ 修改配置并启动

**修改配置文件** `config/ws_nav_bridge_params.yaml`:
```yaml
robot_id: "robot_001"  # 改成你的机器人ID
```

**启动节点**:
```bash
# 方法1: 快速启动（Linux）
./src/ws_nav_bridge/scripts/quick_start.sh robot_001

# 方法2: Launch文件
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py robot_id:=robot_001
```

---

## 📦 项目文件清单

```
ws_nav_bridge/
├── 📄 核心代码
│   └── ws_nav_bridge/ws_nav_bridge_node.py  ← 主节点 ⭐
│
├── ⚙️ 配置
│   ├── config/ws_nav_bridge_params.yaml     ← 参数配置
│   └── launch/ws_nav_bridge.launch.py       ← 启动文件
│
├── 🛠️ 工具
│   ├── scripts/install_dependencies.sh      ← Linux依赖安装
│   ├── scripts/install_dependencies.bat     ← Windows依赖安装
│   └── scripts/quick_start.sh               ← 快速启动
│
├── 📝 示例
│   ├── examples/test_websocket_client.py    ← Python测试客户端
│   └── examples/test_websocket.html         ← 网页测试界面 ⭐
│
└── 📚 文档
    ├── README.md                            ← 项目说明
    ├── USAGE_GUIDE.md                       ← 详细使用指南 ⭐
    ├── PROJECT_SUMMARY.md                   ← 项目总结
    ├── QUICK_REFERENCE.md                   ← 快速参考
    └── START_HERE.md                        ← 本文档
```

---

## 🏗️ 系统架构

```
外部控制端 (网页/云)
    ↓ WebSocket
    ↓ ws://websocket.lovelyrobot.cn:8874/websocket/{机器人id}
    ↓
ROS2 节点: ws_nav_bridge
    ↓ 接收JSON坐标点
    ↓ 调用Nav2 action
    ↓
Nav2 导航系统
    ↓
机器人底盘
```

---

## 📡 WebSocket通信

### 连接URL

```
ws://websocket.lovelyrobot.cn:8874/websocket/{机器人ID}
```

### 消息格式

#### 单点导航
```json
{
  "type": "navigate",
  "x": 1.0,
  "y": 2.0
}
```

#### 多点导航
```json
{
  "type": "navigate",
  "waypoints": [
    {"x": 1.0, "y": 2.0},
    {"x": 3.0, "y": 4.0},
    {"x": 5.0, "y": 6.0}
  ]
}
```

#### 取消导航
```json
{"type": "cancel"}
```

#### 查询状态
```json
{"type": "status"}
```

---

## 🧪 测试步骤

### 测试1: 使用Python测试客户端

```bash
cd src/ws_nav_bridge/examples
python3 test_websocket_client.py
```

**交互式菜单**:
```
1. 发送单点导航命令
2. 发送多点导航命令
3. 取消导航
4. 查询状态
5. 退出
```

### 测试2: 使用网页测试界面 ⭐

1. 用浏览器打开 `examples/test_websocket.html`
2. 输入机器人ID（例如：robot_001）
3. 点击"连接"按钮
4. 输入目标坐标（X, Y）
5. 点击"发送导航命令"

**网页界面功能**:
- ✅ 单点导航
- ✅ 多点导航（可添加多个点）
- ✅ 取消导航
- ✅ 状态查询
- ✅ 实时通信日志

### 测试3: 实际机器人测试

**前提条件**:
1. ✅ 机器人已启动
2. ✅ Nav2导航系统已运行
3. ✅ 地图已加载
4. ✅ 机器人已定位

**测试流程**:
```bash
# 终端1: 启动机器人和Nav2
ros2 launch nav2_bringup navigation_launch.py

# 终端2: 启动WebSocket桥接节点
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py robot_id:=robot_001

# 终端3: 发送测试命令（使用Python脚本或网页）
cd src/ws_nav_bridge/examples
python3 test_websocket_client.py
```

---

## ⚙️ 关键参数

编辑 `config/ws_nav_bridge_params.yaml`:

```yaml
ws_nav_bridge_node:
  ros__parameters:
    # 机器人ID（必须修改）
    robot_id: "robot_001"
    
    # WebSocket服务器地址
    websocket_server: "ws://websocket.lovelyrobot.cn:8874"
    
    # 重连间隔（秒）
    reconnect_interval: 5.0
    
    # 坐标系（通常是map）
    frame_id: "map"
```

---

## 🛠️ 故障排查

### ❌ WebSocket连接失败

```bash
# 检查网络
ping websocket.lovelyrobot.cn

# 检查端口
telnet websocket.lovelyrobot.cn 8874
```

### ❌ Nav2 action服务器不可用

```bash
# 检查Nav2是否运行
ros2 action list | grep navigate_to_pose

# 启动Nav2
ros2 launch nav2_bringup navigation_launch.py
```

### ❌ 编译失败

```bash
# 清理后重新编译
rm -rf build/ install/ log/
colcon build --packages-select ws_nav_bridge
```

### ❌ 依赖缺失

```bash
# 安装websockets
pip3 install websockets

# 验证安装
python3 -c "import websockets; print(websockets.__version__)"
```

### ❌ 查看详细日志

```bash
# 调试模式
ros2 run ws_nav_bridge ws_nav_bridge_node --ros-args --log-level debug
```

---

## 📚 文档导航

1. **快速入门** → [README.md](README.md)
2. **详细使用指南** → [USAGE_GUIDE.md](USAGE_GUIDE.md) ⭐
3. **项目总结** → [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)
4. **快速参考** → [QUICK_REFERENCE.md](QUICK_REFERENCE.md)

---

## 🎯 核心特性

✅ **WebSocket通信**: 支持远程控制  
✅ **单点导航**: 导航到指定坐标  
✅ **多点导航**: 依次导航到多个点  
✅ **导航取消**: 随时取消当前任务  
✅ **状态反馈**: 实时状态更新  
✅ **自动重连**: 断线自动重连  
✅ **易于测试**: 提供Python和网页测试工具  
✅ **完整文档**: 详细的使用说明  

---

## 🚦 状态检查

- [x] ✅ 代码已完成
- [x] ✅ 文档已齐全
- [x] ✅ 测试工具已提供
- [ ] ⏳ 待编译测试
- [ ] ⏳ 待实际机器人验证

---

## 💡 温馨提示

1. **机器人ID**: 每个机器人需要唯一的ID
2. **WebSocket URL**: 格式为 `ws://server:port/websocket/{robot_id}`
3. **坐标系**: 确保坐标点在正确的坐标系（默认map）
4. **Nav2依赖**: 必须先启动Nav2导航系统
5. **网络稳定**: WebSocket需要稳定的网络连接
6. **测试建议**: 先用网页测试界面验证通信，再进行实际导航

---

## 🎉 准备好了吗？

### 完整启动流程

```bash
# 1. 安装依赖（首次运行）
pip3 install websockets

# 2. 编译包
cd ~/wheeltec_ros2
colcon build --packages-select ws_nav_bridge
source install/setup.bash

# 3. 修改配置
# 编辑 src/ws_nav_bridge/config/ws_nav_bridge_params.yaml
# 修改 robot_id 为你的机器人ID

# 4. 启动节点
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py robot_id:=robot_001

# 5. 测试（新终端）
cd src/ws_nav_bridge/examples
python3 test_websocket_client.py
# 或打开 test_websocket.html
```

**祝您使用顺利！** 🚀

---

## 📞 需要帮助？

- 查看 [USAGE_GUIDE.md](USAGE_GUIDE.md) 获取详细说明
- 查看 [QUICK_REFERENCE.md](QUICK_REFERENCE.md) 获取快速参考
- 查看 [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) 了解项目详情

---

*如有问题，请查阅相关文档或提交Issue*

