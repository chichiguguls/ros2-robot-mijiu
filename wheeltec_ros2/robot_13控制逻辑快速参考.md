# robot_13 控制逻辑快速参考

## 🎯 控制逻辑表

| flag | flagType | 动作 | 说明 |
|------|----------|------|------|
| `false` | 任意 | **停止跟随** | 执行 `stop` 命令，停止UWB节点 |
| `true` | `"1"` | **启动跟随** | 执行启动命令，启动UWB跟随 |
| `true` | `"0"` | **遥控模式** | 不启动跟随，只是停止机器人 |

---

## 📡 消息示例

### 1️⃣ 启动跟随

```json
{
    "message_location": "robot_13",
    "receivingUserId": "1_robot_8",
    "flag": true,
    "flagType": "1"    // ⭐ 1=跟随
}
```

**结果**：启动 UWB 跟随

---

### 2️⃣ 停止跟随

```json
{
    "message_location": "robot_13",
    "receivingUserId": "1_robot_8",
    "flag": false,
    "flagType": "0"    // 任意值都可以
}
```

**结果**：停止 UWB 跟随

---

### 3️⃣ 遥控模式（不跟随）

```json
{
    "message_location": "robot_13",
    "receivingUserId": "1_robot_8",
    "flag": true,
    "flagType": "0"    // ⭐ 0=遥控
}
```

**结果**：不启动跟随，机器人停止

---

## 🔄 决策树

```
收到 robot_13 消息
    ↓
检查 flag 字段
    │
    ├─ flag = false ────────→ 停止跟随
    │                         └─ 执行: ./start_uwb_and_usart.sh stop
    │
    └─ flag = true ─────────→ 检查 flagType
                              │
                              ├─ flagType = "1" ──→ 启动跟随
                              │                     └─ 执行: ./start_uwb_and_usart.sh
                              │
                              └─ flagType = "0" ──→ 遥控模式
                                                    └─ 不启动跟随，停止机器人
```

---

## ✅ 测试命令

```bash
# 1. 编译
cd ~/wheeltec_ros2
colcon build --packages-select ws_nav_bridge
source install/setup.bash

# 2. 启动
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py

# 3. 发送测试消息（通过WebSocket）

# 启动跟随
{"message_location": "robot_13", "flag": true, "flagType": "1"}

# 停止跟随
{"message_location": "robot_13", "flag": false}

# 遥控模式
{"message_location": "robot_13", "flag": true, "flagType": "0"}

# 4. 验证UWB节点
ros2 node list | grep uwb
```

---

## 📝 日志识别

### 启动跟随
```
[INFO] 🎯 robot_13控制: flag=True, flagType=1
[INFO] 🚶 flag=true + flagType=1，启动跟随
[INFO] ✅ 跟随脚本启动成功
```

### 停止跟随
```
[INFO] 🎯 robot_13控制: flag=False, flagType=0
[INFO] 🛑 flag=false，停止跟随
[INFO] ✅ 跟随模式已停止
```

### 遥控模式
```
[INFO] 🎯 robot_13控制: flag=True, flagType=0
[INFO] 🎮 flag=true + flagType=0，遥控模式（不启动跟随）
[INFO] 🛑 机器人已停止
```

---

## ⚠️ 常见错误

### ❌ 错误：flag=true + flagType=0 启动了跟随

**原因**：`flagType="0"` 是遥控模式，不应该启动跟随

**正确**：只有 `flag=true` + `flagType="1"` 才启动跟随

---

### ✅ 正确理解

- `flag` = 开关标志（true/false）
- `flagType` = 模式类型（"0"=遥控，"1"=跟随）
- **两者结合判断**：
  - `flag=false` → 停止（无论flagType）
  - `flag=true` + `flagType="1"` → 启动跟随
  - `flag=true` + `flagType="0"` → 遥控模式（不跟随）

---

**记住：只有 `flag=true` 且 `flagType="1"` 才启动跟随！** 🎯



