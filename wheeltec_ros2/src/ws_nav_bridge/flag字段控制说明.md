# robot_13 flag 字段控制说明

## 🎯 控制方式

### ✅ 完整控制逻辑：`flag` + `flagType`

```json
{
    "message_location": "robot_13",
    "receivingUserId": "1_robot_8",
    "flag": true,                    // ⭐ 开关标志
    "flagType": "1",                 // ⭐ 模式类型：0=遥控，1=跟随
    "sentTime": "2025-10-24 13:36:47"
}
```

### 控制逻辑

| flag | flagType | 动作 | 执行命令 |
|------|----------|------|----------|
| `false` | 任意 | 停止跟随 | `./start_uwb_and_usart.sh stop` |
| `true` | `"1"` | 启动跟随 | `./start_uwb_and_usart.sh` |
| `true` | `"0"` | 遥控模式 | 不启动跟随，停止机器人 |

---

## 📡 消息示例

### 1. 启动跟随（flag: true + flagType: "1"）

```json
{
    "message_location": "robot_13",
    "receivingUserId": "1_robot_8",
    "sentTime": "2025-10-24 13:36:47",
    "flag": true,
    "message": "",
    "flagType": "1",              // ⭐ 1=跟随模式
    "port": "8874",
    "url": "/webSocketApi/webSocketApiController/sendInfoJSON"
}
```

**系统行为**：
1. 识别 `message_location: "robot_13"`
2. 检查 `flag: true` + `flagType: "1"` → 启动跟随
3. 停止机器人当前运动
4. 执行 `./start_uwb_and_usart.sh`
5. 启动 UWB 跟随节点
6. 机器人开始跟随

**预期日志**：
```
[INFO] 🚶 收到robot_13跟随控制消息
[INFO] 🎯 robot_13控制: flag=True, flagType=1
[INFO] 🚶 flag=true + flagType=1，启动跟随
[INFO] 🚀 启动跟随脚本: /home/wheeltec/wheeltec_ros2/src/start_uwb_and_usart.sh
[INFO] ✅ 跟随脚本启动成功
```

---

### 2. 停止跟随（flag: false）

```json
{
    "message_location": "robot_13",
    "receivingUserId": "1_robot_8",
    "sentTime": "2025-10-24 13:36:47",
    "flag": false,
    "message": "",
    "flagType": "0",
    "port": "8874",
    "url": "/webSocketApi/webSocketApiController/sendInfoJSON"
}
```

**系统行为**：
1. 识别 `message_location: "robot_13"`
2. 检查 `flag: false` → 停止跟随
3. 执行 `./start_uwb_and_usart.sh stop`
4. 停止 UWB 跟随节点
5. 停止机器人
6. 切换到遥控模式

**预期日志**：
```
[INFO] 🚶 收到robot_13跟随控制消息
[INFO] 🎯 robot_13控制: flag=False, flagType=0
[INFO] 🛑 flag=false，停止跟随
[INFO] 🎮 切换到遥控模式
[INFO] 🛑 停止跟随模式
[INFO] ✅ 跟随模式已停止
```

---

### 3. 遥控模式（flag: true + flagType: "0"）

```json
{
    "message_location": "robot_13",
    "receivingUserId": "1_robot_8",
    "sentTime": "2025-10-24 13:36:47",
    "flag": true,
    "message": "",
    "flagType": "0",              // ⭐ 0=遥控模式
    "port": "8874",
    "url": "/webSocketApi/webSocketApiController/sendInfoJSON"
}
```

**系统行为**：
1. 识别 `message_location: "robot_13"`
2. 检查 `flag: true` + `flagType: "0"` → 遥控模式
3. 如果正在跟随，停止跟随
4. 停止机器人
5. 不启动跟随脚本

**预期日志**：
```
[INFO] 🚶 收到robot_13跟随控制消息
[INFO] 🎯 robot_13控制: flag=True, flagType=0
[INFO] 🎮 flag=true + flagType=0，遥控模式（不启动跟随）
[INFO] 🛑 机器人已停止
```

---

## 🔄 完整工作流程

```
WebSocket消息: {"message_location": "robot_13", "flag": true}
    ↓
检查 message_location = "robot_13"
    ↓
路由到 _handle_follow_control()
    ↓
检查 flag 字段
    ↓
├─ flag = true ────→ _handle_follow_mode()
│                    ├─ 停止机器人
│                    ├─ 执行: ./start_uwb_and_usart.sh
│                    ├─ 启动 uwb_follower_ros2
│                    ├─ 启动 stm32_usart_ros2
│                    └─ 机器人开始跟随
│
└─ flag = false ───→ _handle_remote_control_mode()
                     ├─ 执行: ./start_uwb_and_usart.sh stop
                     ├─ 停止 UWB 跟随节点
                     ├─ 停止机器人
                     └─ 切换到遥控模式
```

---

## 🔧 兼容性说明

### 优先级顺序

系统会按以下优先级处理：

1. **优先使用 `flag` 字段**（推荐）
   - `flag: true` → 启动跟随
   - `flag: false` → 停止跟随

2. **如果没有 `flag` 字段，使用 `flagType`**（兼容旧版本）
   - `flagType: "1"` → 启动跟随
   - `flagType: "0"` → 停止跟随

### 示例

```json
// 方式1：使用 flag（推荐）
{
    "message_location": "robot_13",
    "flag": true
}

// 方式2：使用 flagType（兼容）
{
    "message_location": "robot_13",
    "flagType": "1"
}
```

---

## ✅ 测试步骤

### 1. 重新编译

```bash
cd ~/wheeltec_ros2
colcon build --packages-select ws_nav_bridge
source install/setup.bash
```

### 2. 启动节点

```bash
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py
```

### 3. 测试启动跟随

**发送消息**：
```json
{
    "message_location": "robot_13",
    "receivingUserId": "1_robot_8",
    "flag": true
}
```

**验证**：
```bash
# 新终端
ros2 node list | grep uwb

# 应该看到:
# /uwb_follower
# /stm32_usart_node
```

### 4. 测试停止跟随

**发送消息**：
```json
{
    "message_location": "robot_13",
    "flag": false
}
```

**验证**：
```bash
# UWB节点应该消失
ros2 node list | grep uwb  # 无输出

# 机器人应该停止
ros2 topic echo /cmd_vel  # 应该看到零速度
```

---

## 📊 消息字段对比

### 你的消息格式（图片中的）

```json
{
    "message_location": "robot_13",
    "receivingUserId": "1_robot_8",
    "sentTime": "2025-10-24 13:36:47",
    "flag": true,              // ⭐ 控制启动/停止
    "message": "",
    "flagType": "0",           // 遥控 1跟随（备用字段）
    "port": "8874",
    "url": "/webSocketApi/webSocketApiController/sendInfoJSON"
}
```

### 系统处理逻辑

1. **检查 `message_location`**
   - 如果是 `"robot_13"` → 进入跟随控制

2. **检查 `flag` 字段**（优先）
   - `true` → 启动跟随
   - `false` → 停止跟随

3. **如果没有 `flag`，检查 `flagType`**（兼容）
   - `"1"` → 启动跟随
   - `"0"` → 停止跟随

---

## 🎯 关键改进

### ✅ 之前方案
- 使用 `flagType: "0"` / `"1"` 控制

### ✅ 现在方案（更新后）
- **优先使用 `flag: true` / `false`**
- 更符合你的实际消息格式
- 更直观易懂
- 兼容旧版本 `flagType`

---

## 📝 快速命令

```bash
# 编译
colcon build --packages-select ws_nav_bridge
source install/setup.bash

# 启动
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py

# 测试启动跟随（WebSocket发送）
# {"message_location": "robot_13", "flag": true}

# 测试停止跟随（WebSocket发送）
# {"message_location": "robot_13", "flag": false}

# 验证UWB节点
ros2 node list | grep uwb

# 监控速度
ros2 topic echo /cmd_vel
```

---

## 🎉 总结

### 核心控制逻辑

| 消息 | 系统行为 |
|------|----------|
| `{"message_location": "robot_13", "flag": true}` | 启动跟随 ✅ |
| `{"message_location": "robot_13", "flag": false}` | 停止跟随 🛑 |

**简单直观，与你的消息格式完美匹配！** 🎊

