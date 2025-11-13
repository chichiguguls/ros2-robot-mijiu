# 🤖 WebSocket跟随控制系统 (robot_13)

> 为wheeltec机器人添加WebSocket控制的遥控/跟随模式切换功能

---

## 🎯 一句话介绍

通过WebSocket消息（`message_location: robot_13`）控制机器人在**遥控模式**和**UWB跟随模式**之间切换，`flagType="1"`时自动启动UWB跟随脚本。

---

## ⚡ 快速开始（3步启动）

```bash
# 1️⃣ 编译
cd ~/wheeltec_ros2
colcon build --packages-select ws_nav_bridge
source install/setup.bash

# 2️⃣ 测试
./test_follow_control.sh

# 3️⃣ 启动
./start_follow_control.sh
```

---

## 📡 消息格式

### 启动跟随模式
```json
{
    "message_location": "robot_13",
    "receivingUserId": "1_robot_8",
    "flag": true,
    "flagType": "1",
    "sentTime": "2025-10-24 14:00:00"
}
```

### 停止跟随（切换到遥控）
```json
{
    "message_location": "robot_13",
    "flagType": "0"
}
```

---

## 🏗️ 系统架构

```
WebSocket服务器 (ws://websocket.lovelyrobot.cn:8874)
        │
        ├─ robot_8  → 导航控制（单点/多点导航，速度控制）
        │
        └─ robot_13 → 跟随控制（遥控/跟随模式切换）★
                │
                ├─ flagType="0" → 遥控模式（停止跟随）
                │
                └─ flagType="1" → 跟随模式
                        │
                        └─→ 自动执行: ./start_uwb_and_usart.sh
                                │
                                ├─→ 启动 uwb_follower_ros2
                                └─→ 启动 stm32_usart_ros2
```

---

## 📁 文件结构

```
wheeltec_ros2/
├── 🚀 start_follow_control.sh          # 启动脚本（一键启动）
├── 🧪 test_follow_control.sh           # 测试脚本（验证安装）
├── 📖 README_WebSocket跟随控制.md      # 本文档
├── 📝 WebSocket跟随控制实施总结.md     # 详细总结
│
└── src/ws_nav_bridge/
    ├── ws_nav_bridge/
    │   └── 🎯 ws_follow_control_node.py     # 核心节点
    ├── launch/
    │   └── ws_follow_control.launch.py      # Launch文件
    ├── config/
    │   └── ws_follow_control_params.yaml    # 配置文件
    ├── 📚 WebSocket跟随控制使用指南.md     # 完整文档
    └── 📋 robot_13快速参考.md              # 快速参考卡
```

---

## 🎮 使用流程

### 完整启动流程

```bash
# 终端1: 底盘（必须）
ros2 launch turn_on_wheeltec_robot turn_on_wheeltec_robot.launch.py

# 终端2: robot_8导航节点（可选）
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py

# 终端3: robot_13跟随控制节点
./start_follow_control.sh
```

### 控制流程

| 步骤 | WebSocket消息 | 系统动作 |
|------|---------------|----------|
| 1️⃣ 启动跟随 | `flagType="1"` | 停止机器人 → 执行跟随脚本 → 开始跟随 |
| 2️⃣ 停止跟随 | `flagType="0"` | 停止跟随脚本 → 机器人停止 → 切换遥控 |

---

## 🔑 关键特性

| 特性 | 说明 |
|------|------|
| ✅ **双频道隔离** | robot_8（导航）+ robot_13（跟随），互不干扰 |
| ✅ **自动化管理** | 跟随脚本自动启停，进程全托管 |
| ✅ **安全保护** | 模式切换前自动停止，异常自动清理 |
| ✅ **实时反馈** | WebSocket状态推送 |
| ✅ **易于集成** | 3行代码启动，1个JSON切换模式 |

---

## 📊 功能对比

| 项目 | robot_8 | robot_13 ★ |
|------|---------|-----------|
| **WebSocket频道** | `/webSocket/1_robot_8` | `/webSocket/robot_13` |
| **消息标识** | `receivingUserId` | `message_location` |
| **控制字段** | `exerciseType` | `flagType` |
| **功能** | 导航、速度控制 | 遥控/跟随切换 |
| **控制命令** | 0-6 (导航/运动) | 0/1 (遥控/跟随) |
| **是否可同时运行** | ✅ 可以 | ✅ 可以 |

---

## 🧪 验证安装

```bash
cd ~/wheeltec_ros2
./test_follow_control.sh
```

**预期输出**：
```
✓ ROS2环境文件
✓ 跟随脚本存在
✓ ws_nav_bridge包
✓ 配置文件存在
...
✅ 所有测试通过！系统已就绪。
```

---

## 🐛 常见问题

### Q1: 跟随脚本启动失败？
```bash
# 检查权限
chmod +x ~/wheeltec_ros2/start_uwb_and_usart.sh

# 手动测试
./start_uwb_and_usart.sh
```

### Q2: 节点启动失败？
```bash
# 重新编译
cd ~/wheeltec_ros2
colcon build --packages-select ws_nav_bridge
source install/setup.bash
```

### Q3: WebSocket连接失败？
- 检查网络连接
- 验证服务器地址：`ws://websocket.lovelyrobot.cn:8874`
- 查看节点日志：`ros2 node info /ws_follow_control`

---

## 📚 完整文档

| 文档 | 内容 | 推荐阅读 |
|------|------|----------|
| **本README** | 快速开始 | ⭐⭐⭐⭐⭐ |
| `robot_13快速参考.md` | 快速参考卡 | ⭐⭐⭐⭐⭐ |
| `WebSocket跟随控制使用指南.md` | 完整使用文档 | ⭐⭐⭐⭐ |
| `WebSocket跟随控制实施总结.md` | 技术实施总结 | ⭐⭐⭐ |

---

## 🎯 核心代码片段

### 发送跟随命令（Python示例）

```python
import websockets
import json

async def start_follow():
    uri = "ws://websocket.lovelyrobot.cn:8874/webSocket/robot_13"
    
    async with websockets.connect(uri) as websocket:
        message = {
            "message_location": "robot_13",
            "receivingUserId": "1_robot_8",
            "flag": True,
            "flagType": "1",  # 启动跟随
            "sentTime": "2025-10-24 14:00:00"
        }
        
        await websocket.send(json.dumps(message))
        print("✅ 跟随命令已发送")
```

### 停止跟随

```python
message["flagType"] = "0"  # 切换到遥控模式
```

---

## 🔧 配置参数

编辑 `src/ws_nav_bridge/config/ws_follow_control_params.yaml`：

```yaml
ws_follow_control:
  ros__parameters:
    robot_id: 'robot_13'
    websocket_server: 'ws://websocket.lovelyrobot.cn:8874'
    follow_script_path: '/home/wheeltec/wheeltec_ros2/start_uwb_and_usart.sh'
    reconnect_interval: 5.0
    linear_speed: 0.3
    angular_speed: 0.5
```

---

## 📞 紧急停止

```bash
# 停止跟随控制节点
./start_follow_control.sh stop

# 或强制停止
pkill -f ws_follow_control_node

# 停止UWB跟随
./start_uwb_and_usart.sh stop
```

---

## 🎊 实施状态

| 阶段 | 状态 | 完成度 |
|------|------|--------|
| 核心功能开发 | ✅ 完成 | 100% |
| 配置文件创建 | ✅ 完成 | 100% |
| 启动脚本编写 | ✅ 完成 | 100% |
| 测试脚本编写 | ✅ 完成 | 100% |
| 使用文档编写 | ✅ 完成 | 100% |
| 快速参考卡 | ✅ 完成 | 100% |
| 实施总结 | ✅ 完成 | 100% |

---

## 🚀 下一步

```bash
# 1. 编译并测试
cd ~/wheeltec_ros2
colcon build --packages-select ws_nav_bridge
source install/setup.bash
./test_follow_control.sh

# 2. 启动系统
./start_follow_control.sh

# 3. 发送控制命令（通过WebSocket客户端）
# flagType="1" - 启动跟随
# flagType="0" - 停止跟随
```

---

## 📖 相关项目

- **robot_8 导航控制**: `src/ws_nav_bridge/README.md`
- **UWB跟随脚本**: `start_uwb_and_usart.sh`
- **底盘驱动**: `turn_on_wheeltec_robot`

---

## 📝 更新日志

### v1.0.0 (2025-10-24)
- ✅ 初始版本发布
- ✅ 实现robot_13跟随控制功能
- ✅ 支持遥控/跟随模式切换
- ✅ 自动管理UWB跟随脚本
- ✅ 完整文档和测试脚本

---

<div align="center">

**🎉 WebSocket跟随控制系统已就绪！**

**开始使用：`./start_follow_control.sh`**

[📚 完整文档](src/ws_nav_bridge/WebSocket跟随控制使用指南.md) • 
[📋 快速参考](src/ws_nav_bridge/robot_13快速参考.md) • 
[🧪 运行测试](test_follow_control.sh)

</div>



