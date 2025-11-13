# WebSocket跟随控制使用指南 (robot_13)

## 📖 概述

本指南介绍如何使用WebSocket跟随控制功能，实现**遥控模式**和**UWB跟随模式**的无缝切换。

---

## 🏗️ 系统架构

### 两个独立的WebSocket控制频道

```
┌─────────────────────────────────────────────────────────────┐
│                    WebSocket服务器                            │
│          ws://websocket.lovelyrobot.cn:8874                  │
└──────────────┬────────────────────────┬─────────────────────┘
               │                        │
         robot_8 频道              robot_13 频道
               │                        │
               ▼                        ▼
    ┌────────────────────┐   ┌────────────────────┐
    │  导航控制节点      │   │  跟随控制节点      │
    │ ws_nav_bridge      │   │ ws_follow_control  │
    ├────────────────────┤   ├────────────────────┤
    │ • 单点/多点导航    │   │ • 遥控模式(flagType=0)│
    │ • 速度控制         │   │ • 跟随模式(flagType=1)│
    │ • 前进/后退/转弯   │   │ • UWB跟随启动      │
    └────────────────────┘   └────────────────────┘
               │                        │
               └────────┬───────────────┘
                        ▼
                 ┌──────────────┐
                 │  机器人底盘  │
                 │   /cmd_vel   │
                 └──────────────┘
```

---

## 🎯 功能对比

| 频道 | 功能 | 消息标识 | 控制类型 |
|------|------|----------|----------|
| **robot_8** | 导航与运动控制 | `receivingUserId: "1_robot_8"` | `exerciseType: 0-6` |
| **robot_13** | 跟随模式控制 | `message_location: "robot_13"` | `flagType: "0"/"1"` |

---

## 📡 消息协议

### robot_13 消息格式

```json
{
    "message_location": "robot_13",          // ⭐ 必须是robot_13
    "receivingUserId": "1_robot_8",          // 目标机器人ID
    "sentTime": "2025-10-24 13:36:47",
    "flag": true,                             // 开关标志
    "message": "",                            // 预留字段
    "flagType": "0",                          // ⭐ 控制类型
    "port": "8874",
    "url": "/webSocketApi/webSocketApiController/sendInfoJSON"
}
```

### flagType 控制类型

| flagType | 模式 | 功能 |
|----------|------|------|
| `"0"` | 🎮 遥控模式 | 停止跟随，允许手动控制 |
| `"1"` | 🚶 跟随模式 | 启动UWB跟随脚本，自动跟随目标 |

---

## 🚀 快速开始

### 1. 编译功能包

```bash
cd ~/wheeltec_ros2

# 编译WebSocket桥接包
colcon build --packages-select ws_nav_bridge

# 加载环境
source install/setup.bash
```

### 2. 配置跟随脚本路径

编辑配置文件（如果路径不同）：

```bash
nano src/ws_nav_bridge/config/ws_follow_control_params.yaml
```

修改：
```yaml
ws_follow_control:
  ros__parameters:
    # 跟随脚本的实际路径
    follow_script_path: '/home/wheeltec/wheeltec_ros2/start_uwb_and_usart.sh'
```

### 3. 启动跟随控制节点

#### 方法1：使用启动脚本（推荐）

```bash
cd ~/wheeltec_ros2
./start_follow_control.sh
```

#### 方法2：使用ROS2 launch

```bash
cd ~/wheeltec_ros2
source install/setup.bash

ros2 launch ws_nav_bridge ws_follow_control.launch.py
```

#### 方法3：直接运行节点

```bash
cd ~/wheeltec_ros2
source install/setup.bash

ros2 run ws_nav_bridge ws_follow_control_node
```

### 4. 验证节点运行

**新终端**：
```bash
# 检查节点
ros2 node list | grep follow

# 预期输出
/ws_follow_control
```

---

## 🎮 使用流程

### 场景1：启动跟随模式

1. **发送跟随命令**（通过WebSocket客户端）：

```json
{
    "message_location": "robot_13",
    "receivingUserId": "1_robot_8",
    "flag": true,
    "flagType": "1",
    "sentTime": "2025-10-24 14:00:00"
}
```

2. **节点自动执行**：
   - ✅ 停止机器人当前运动
   - ✅ 执行 `./start_uwb_and_usart.sh`
   - ✅ 启动 `uwb_follower_ros2` 节点
   - ✅ 启动 `stm32_usart_ros2` 节点
   - ✅ 机器人开始跟随UWB标签

3. **验证跟随运行**：

```bash
# 检查跟随节点
ros2 node list | grep uwb

# 预期输出
/uwb_follower
/stm32_usart_node
```

---

### 场景2：切换到遥控模式

1. **发送遥控命令**（通过WebSocket客户端）：

```json
{
    "message_location": "robot_13",
    "receivingUserId": "1_robot_8",
    "flag": true,
    "flagType": "0",
    "sentTime": "2025-10-24 14:05:00"
}
```

2. **节点自动执行**：
   - ✅ 调用 `./start_uwb_and_usart.sh stop`
   - ✅ 停止 `uwb_follower_ros2` 和 `stm32_usart_ros2`
   - ✅ 机器人停止移动
   - ✅ 切换到遥控模式（可通过robot_8发送速度命令）

---

## 🔧 配置参数

### 完整参数列表

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `robot_id` | `robot_13` | WebSocket频道ID |
| `websocket_server` | `ws://websocket.lovelyrobot.cn:8874` | WebSocket服务器地址 |
| `follow_script_path` | `~/wheeltec_ros2/start_uwb_and_usart.sh` | UWB跟随脚本路径 |
| `reconnect_interval` | `5.0` | 断线重连间隔（秒） |
| `linear_speed` | `0.3` | 遥控模式线速度(m/s) |
| `angular_speed` | `0.5` | 遥控模式角速度(rad/s) |

### 自定义参数启动

```bash
ros2 launch ws_nav_bridge ws_follow_control.launch.py \
  robot_id:=robot_13 \
  follow_script_path:=/home/wheeltec/wheeltec_ros2/start_uwb_and_usart.sh \
  linear_speed:=0.4 \
  angular_speed:=0.6
```

---

## 🐛 调试与测试

### 1. 检查WebSocket连接

```bash
# 查看节点日志
ros2 node info /ws_follow_control

# 预期输出包含
✅ WebSocket连接成功！
🤖 跟随控制机器人ID: robot_13
```

### 2. 手动测试跟随脚本

```bash
# 测试脚本是否能正常启动
cd ~/wheeltec_ros2
./start_uwb_and_usart.sh

# 等待2-3秒，检查节点
ros2 node list | grep uwb

# 停止测试
./start_uwb_and_usart.sh stop
```

### 3. 监控话题

```bash
# 监控速度命令（跟随模式会发布到这里）
ros2 topic echo /cmd_vel

# 监控UWB数据（如果有）
ros2 topic list | grep uwb
```

### 4. 查看节点日志

```bash
# 实时查看日志
ros2 run rqt_console rqt_console

# 或在启动时查看
ros2 launch ws_nav_bridge ws_follow_control.launch.py --ros-args --log-level debug
```

---

## 📊 状态反馈

节点会通过WebSocket发送状态消息：

```json
{
    "type": "status",
    "robot_id": "robot_13",
    "message_location": "robot_13",
    "status": "following",           // 状态类型
    "message": "UWB跟随模式已启动",  // 状态描述
    "flagType": "1",                 // 当前模式
    "timestamp": 1729758407
}
```

### 状态类型

| status | 说明 |
|--------|------|
| `connected` | WebSocket已连接 |
| `remote_control` | 已切换到遥控模式 |
| `following` | UWB跟随模式运行中 |
| `stopped` | 机器人已停止 |
| `error` | 发生错误 |

---

## ⚠️ 注意事项

### 1. 脚本路径配置
- 确保 `follow_script_path` 指向正确的脚本位置
- 脚本必须有执行权限：`chmod +x start_uwb_and_usart.sh`

### 2. 节点冲突
- `robot_8` 和 `robot_13` 可以同时运行（不同功能）
- 跟随模式和导航模式**不能同时运行**（都控制`/cmd_vel`）

### 3. 安全停止
- 节点关闭时会自动停止跟随进程
- 紧急停止：`pkill -f uwb_follower`

### 4. 网络延迟
- WebSocket断线时会自动重连
- 重连间隔可通过 `reconnect_interval` 调整

---

## 🔄 与robot_8协同工作

### 推荐工作流程

```mermaid
graph LR
    A[启动底盘] --> B[启动robot_8导航节点]
    B --> C[启动robot_13跟随节点]
    C --> D{选择模式}
    D -->|需要导航| E[使用robot_8发送目标点]
    D -->|需要跟随| F[使用robot_13切换到跟随模式]
    E --> G[导航完成]
    F --> H[跟随运行中]
    G --> D
    H -->|切换| I[发送flagType=0]
    I --> D
```

### 启动所有节点

**终端1：底盘**
```bash
ros2 launch turn_on_wheeltec_robot turn_on_wheeltec_robot.launch.py
```

**终端2：robot_8导航节点**
```bash
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py
```

**终端3：robot_13跟随节点**
```bash
./start_follow_control.sh
```

---

## 📝 常见问题

### Q1: 收不到WebSocket消息？
**检查**：
- `message_location` 是否为 `"robot_13"`
- WebSocket URL是否正确连接
- 查看节点日志是否有连接成功提示

### Q2: 跟随脚本启动失败？
**检查**：
- 脚本路径是否正确
- 脚本是否有执行权限
- 依赖节点是否编译（uwb_follower_ros2, stm32_usart_ros2）

### Q3: 切换模式无响应？
**检查**：
- flagType格式是否正确（字符串 `"0"` 或 `"1"`）
- 机器人ID是否匹配
- 跟随进程是否正常运行（`ps aux | grep uwb`）

### Q4: 跟随模式停不下来？
**手动停止**：
```bash
# 停止跟随脚本
~/wheeltec_ros2/start_uwb_and_usart.sh stop

# 强制停止节点
pkill -f uwb_follower
pkill -f stm32_usart
```

---

## 🎉 总结

### ✅ 功能特点
- 🔀 **双频道隔离**：robot_8导航 + robot_13跟随，互不干扰
- 🚀 **自动启停**：跟随脚本自动启动/停止
- 🔄 **无缝切换**：遥控/跟随模式快速切换
- 📡 **实时反馈**：WebSocket状态推送

### 📌 关键点
1. `message_location: "robot_13"` - 必须！
2. `flagType: "0"/"1"` - 控制模式切换
3. 跟随脚本路径正确配置
4. 节点独立运行，互不冲突

---

## 📚 相关文档

- [WebSocket导航桥接使用指南](README.md)
- [UWB跟随脚本说明](../../start_uwb_and_usart.sh)
- [消息协议详细说明](消息协议说明.md)

---

**祝你使用愉快！** 🎊



