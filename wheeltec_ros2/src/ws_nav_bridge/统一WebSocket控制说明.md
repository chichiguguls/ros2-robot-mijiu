# 统一WebSocket控制说明 (robot_8 + robot_13)

## 🎯 概述

**单节点，双功能**：`ws_nav_bridge_node` 现在支持根据 `message_location` 字段自动区分两种控制功能：

- `message_location: "robot_13"` → **跟随控制**（UWB跟随/遥控切换）
- `message_location: "robot_8"` 或无此字段 → **导航控制**（单点/多点导航，速度控制）

---

## 📡 消息协议

### 1. robot_13 - 跟随控制

```json
{
    "message_location": "robot_13",      // ⭐ 关键标识
    "receivingUserId": "1_robot_8",      // 机器人ID
    "flag": true,
    "flagType": "1",                      // "0"=遥控, "1"=跟随
    "sentTime": "2025-10-24 13:36:47"
}
```

**flagType 说明**：
- `"0"` → 遥控模式（停止UWB跟随，停止机器人）
- `"1"` → 跟随模式（启动 `start_uwb_and_usart.sh` 脚本）

---

### 2. robot_8 - 导航控制

```json
{
    "receivingUserId": "1_robot_8",      // 机器人ID
    "exerciseType": 0,                   // 控制类型
    "message": [                         // 坐标数据（exerciseType=0或1时）
        {"x": 1.0, "y": 2.0, "qw": 1.0}
    ],
    "sentTime": "2025-10-24 13:36:47"
}
```

**exerciseType 说明**：
- `0` → 单点导航
- `1` → 多点导航
- `2` → 前进
- `3` → 后退
- `4` → 左转
- `5` → 右转
- `6` → 停止

---

## 🔄 工作流程

### 判断逻辑

```
收到WebSocket消息
    ↓
检查 message_location 字段
    │
    ├─ "robot_13" ────→ 跟随控制功能
    │                    ├─ flagType="0" → 遥控模式
    │                    └─ flagType="1" → 启动UWB跟随
    │
    └─ "robot_8" / 无 ──→ 导航控制功能
                         ├─ exerciseType=0 → 单点导航
                         ├─ exerciseType=1 → 多点导航
                         ├─ exerciseType=2-6 → 速度控制
                         └─ ...
```

---

## 🚀 使用示例

### 场景1：启动UWB跟随

**发送消息**：
```json
{
    "message_location": "robot_13",
    "receivingUserId": "1_robot_8",
    "flagType": "1"
}
```

**系统行为**：
1. 识别 `message_location: "robot_13"` → 调用跟随控制功能
2. 检查 `flagType: "1"` → 启动跟随模式
3. 停止机器人当前运动
4. 执行 `./start_uwb_and_usart.sh`
5. 启动 `uwb_follower_ros2` 和 `stm32_usart_ros2` 节点
6. 机器人开始跟随UWB标签

---

### 场景2：停止跟随，切换遥控

**发送消息**：
```json
{
    "message_location": "robot_13",
    "receivingUserId": "1_robot_8",
    "flagType": "0"
}
```

**系统行为**：
1. 识别 `message_location: "robot_13"` → 调用跟随控制功能
2. 检查 `flagType: "0"` → 切换遥控模式
3. 执行 `./start_uwb_and_usart.sh stop`
4. 停止 UWB 跟随节点
5. 停止机器人
6. 可通过 robot_8 发送速度命令控制

---

### 场景3：单点导航（robot_8）

**发送消息**：
```json
{
    "receivingUserId": "1_robot_8",
    "exerciseType": 0,
    "message": [
        {"x": 2.5, "y": 3.0, "qw": 1.0}
    ]
}
```

**系统行为**：
1. 无 `message_location` 或 不是 `"robot_13"` → 导航控制功能
2. 检查 `exerciseType: 0` → 单点导航
3. 调用 Nav2 导航到目标点

---

### 场景4：前进控制（robot_8）

**发送消息**：
```json
{
    "receivingUserId": "1_robot_8",
    "exerciseType": 2
}
```

**系统行为**：
1. 导航控制功能
2. `exerciseType: 2` → 前进
3. 发布速度命令 `/cmd_vel` (linear.x = 0.3)

---

## 🔧 配置文件

### `ws_nav_bridge_params.yaml`

```yaml
ws_nav_bridge_node:
  ros__parameters:
    # 机器人ID
    robot_id: "1_robot_8"
    
    # WebSocket服务器
    websocket_server: "ws://websocket.lovelyrobot.cn:8874"
    
    # 速度参数
    linear_speed: 0.3
    angular_speed: 0.5
    
    # ⭐ robot_13 跟随脚本路径
    follow_script_path: "/home/wheeltec/wheeltec_ros2/src/start_uwb_and_usart.sh"
```

---

## ✅ 启动和验证

### 1. 编译

```bash
cd ~/wheeltec_ros2
colcon build --packages-select ws_nav_bridge
source install/setup.bash
```

### 2. 启动节点

```bash
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py
```

### 3. 验证节点运行

```bash
# 检查节点
ros2 node list | grep ws_nav_bridge

# 查看日志（应该看到）
# ✅ WebSocket导航桥接节点已启动
# 🚶 支持robot_13跟随控制，脚本路径: ...
```

### 4. 测试消息

**测试跟随控制（robot_13）**：
```bash
# 通过WebSocket客户端发送
{"message_location": "robot_13", "flagType": "1"}
```

**测试导航控制（robot_8）**：
```bash
# 通过WebSocket客户端发送
{"receivingUserId": "1_robot_8", "exerciseType": 6}  # 停止
```

---

## 🔍 日志输出

### robot_13 消息日志

```
[INFO] 收到消息: {"message_location": "robot_13", "flagType": "1", ...}
[INFO] 🚶 收到robot_13跟随控制消息
[INFO] 🎯 robot_13控制类型: flagType=1
[INFO] 🚶 切换到跟随模式
[INFO] 🛑 机器人已停止
[INFO] 🚀 启动跟随脚本: /home/wheeltec/wheeltec_ros2/start_uwb_and_usart.sh
[INFO] ✅ 跟随脚本启动成功
```

### robot_8 消息日志

```
[INFO] 收到消息: {"receivingUserId": "1_robot_8", "exerciseType": 0, ...}
[INFO] 收到单点导航任务
[INFO] 发送导航目标: x=2.50, y=3.00
[INFO] 导航目标已接受，开始导航...
[INFO] ✅ 导航成功！
```

---

## 📊 功能对比

| 功能 | message_location | 控制字段 | 主要用途 |
|------|-----------------|----------|----------|
| **robot_13** | `"robot_13"` | `flagType` | UWB跟随/遥控切换 |
| **robot_8** | 无 或 `"robot_8"` | `exerciseType` | 导航、速度控制 |

---

## 🎯 关键优势

### ✅ 统一节点管理
- 一个节点处理所有功能
- 简化部署和维护
- 减少资源占用

### ✅ 智能消息路由
- 自动根据 `message_location` 分发
- 两种功能完全独立
- 互不干扰

### ✅ 灵活扩展
- 可轻松添加新功能（如 `robot_14`）
- 统一的消息处理框架

---

## ⚠️ 注意事项

### 1. 消息字段优先级
- `message_location` 优先级最高
- 如果有 `message_location: "robot_13"`，会忽略 `exerciseType`

### 2. 功能冲突
- 跟随模式和导航模式**不能同时运行**（都控制 `/cmd_vel`）
- 建议：使用 robot_13 控制跟随，停止跟随后再用 robot_8 导航

### 3. 脚本路径
- 确保 `follow_script_path` 正确
- 脚本必须有执行权限：`chmod +x start_uwb_and_usart.sh`

---

## 🐛 调试

### 查看实时日志
```bash
ros2 node info /ws_nav_bridge_node

# 或查看详细日志
ros2 run ws_nav_bridge ws_nav_bridge_node --ros-args --log-level debug
```

### 检查跟随节点
```bash
# 跟随模式运行时应该看到
ros2 node list | grep uwb

# 输出:
# /uwb_follower
# /stm32_usart_node
```

### 手动测试跟随脚本
```bash
# 手动启动
./start_uwb_and_usart.sh

# 手动停止
./start_uwb_and_usart.sh stop
```

---

## 📝 快速命令参考

```bash
# 编译
colcon build --packages-select ws_nav_bridge

# 启动
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py

# 测试跟随
# WebSocket发送: {"message_location": "robot_13", "flagType": "1"}

# 停止跟随
# WebSocket发送: {"message_location": "robot_13", "flagType": "0"}

# 单点导航
# WebSocket发送: {"receivingUserId": "1_robot_8", "exerciseType": 0, "message": [{"x": 1.0, "y": 2.0}]}

# 停止机器人
# WebSocket发送: {"receivingUserId": "1_robot_8", "exerciseType": 6}
```

---

## 🎉 总结

### ✅ 实现效果

- **单节点**：`ws_nav_bridge_node`
- **双功能**：根据 `message_location` 自动切换
- **零冲突**：robot_8 和 robot_13 功能完全独立

### 🎯 关键字段

| 字段 | 值 | 功能 |
|------|-----|------|
| `message_location` | `"robot_13"` | 跟随控制 |
| `message_location` | 无 / `"robot_8"` | 导航控制 |
| `flagType` | `"0"` / `"1"` | 遥控/跟随切换 |
| `exerciseType` | `0-6` | 导航/速度控制 |

---

**现在，一个节点，两种功能，完美协作！** 🚀

