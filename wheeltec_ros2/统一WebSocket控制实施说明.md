# 统一WebSocket控制实施说明

## ✅ 已完成修改

### 核心概念变更

**之前方案**：两个独立节点
- `ws_nav_bridge_node` - robot_8 导航控制
- `ws_follow_control_node` - robot_13 跟随控制

**现在方案**：单节点双功能 ⭐
- `ws_nav_bridge_node` - 统一节点
  - 根据 `message_location` 字段自动路由
  - `message_location: "robot_13"` → 跟随控制
  - 其他 → 导航控制

---

## 📝 修改的文件

### 1. `src/ws_nav_bridge/ws_nav_bridge/ws_nav_bridge_node.py`

#### 添加的导入
```python
import subprocess
import signal
```

#### 添加的参数
```python
self.declare_parameter('follow_script_path', '/home/wheeltec/wheeltec_ros2/start_uwb_and_usart.sh')
self.follow_script_path = self.get_parameter('follow_script_path').value
```

#### 添加的状态变量
```python
# robot_13 跟随控制状态
self.follow_mode = False  # True=跟随模式, False=遥控模式
self.follow_process = None  # 跟随脚本进程
```

#### 修改 `_handle_message` 函数
```python
async def _handle_message(self, message: str):
    data = json.loads(message)
    
    # ⭐ 优先检查 message_location 字段
    message_location = data.get('message_location', '')
    
    if message_location == 'robot_13':
        # robot_13: 跟随控制功能
        await self._handle_follow_control(data)
        return
    
    # robot_8 或无 message_location: 导航控制功能（原有逻辑）
    # ... 原有代码 ...
```

#### 新增的方法（~140行）
- `_handle_follow_control(data)` - 路由跟随控制
- `_handle_remote_control_mode()` - 处理遥控模式
- `_handle_follow_mode()` - 处理跟随模式
- `_start_follow_script()` - 启动跟随脚本
- `_stop_follow_mode()` - 停止跟随模式
- `_stop_robot()` - 停止机器人

#### 修改 `destroy_node` 函数
```python
def destroy_node(self):
    # 停止跟随模式
    if self.follow_mode:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(self._stop_follow_mode())
    
    # 停止机器人
    self._stop_robot()
    
    # ... 原有代码 ...
```

---

### 2. `src/ws_nav_bridge/config/ws_nav_bridge_params.yaml`

添加配置：
```yaml
# robot_13 跟随控制配置
# 跟随脚本路径（用于启动UWB跟随功能）
follow_script_path: "/home/wheeltec/wheeltec_ros2/src/start_uwb_and_usart.sh"
```

---

## 📡 消息协议

### robot_13 - 跟随控制

```json
{
    "message_location": "robot_13",
    "receivingUserId": "1_robot_8",
    "flagType": "1"
}
```

- `flagType: "0"` → 遥控模式（停止跟随）
- `flagType: "1"` → 跟随模式（启动UWB）

### robot_8 - 导航控制

```json
{
    "receivingUserId": "1_robot_8",
    "exerciseType": 0,
    "message": [{"x": 1.0, "y": 2.0}]
}
```

- `exerciseType: 0-6` → 各种导航和速度控制

---

## 🔄 工作流程

```
WebSocket消息
    ↓
_handle_message()
    ↓
检查 message_location
    │
    ├─ "robot_13" ────→ _handle_follow_control()
    │                    ├─ flagType="0" → _handle_remote_control_mode()
    │                    │                  └─ 停止跟随 + 停止机器人
    │                    │
    │                    └─ flagType="1" → _handle_follow_mode()
    │                                       └─ 启动跟随脚本
    │
    └─ 其他 ──────────→ 原有导航控制逻辑
                       ├─ exerciseType=0 → 单点导航
                       ├─ exerciseType=1 → 多点导航
                       ├─ exerciseType=2-6 → 速度控制
                       └─ ...
```

---

## ✅ 测试步骤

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

### 3. 测试robot_13跟随控制

**启动跟随**：
```json
{
    "message_location": "robot_13",
    "receivingUserId": "1_robot_8",
    "flagType": "1"
}
```

**预期日志**：
```
[INFO] 🚶 收到robot_13跟随控制消息
[INFO] 🎯 robot_13控制类型: flagType=1
[INFO] 🚶 切换到跟随模式
[INFO] 🚀 启动跟随脚本: ...
[INFO] ✅ 跟随脚本启动成功
```

**验证UWB节点**：
```bash
ros2 node list | grep uwb
# 应该看到:
# /uwb_follower
# /stm32_usart_node
```

**停止跟随**：
```json
{
    "message_location": "robot_13",
    "flagType": "0"
}
```

**预期日志**：
```
[INFO] 🎮 切换到遥控模式
[INFO] 🛑 停止跟随模式
[INFO] ✅ 跟随模式已停止
```

### 4. 测试robot_8导航控制

**发送停止命令**：
```json
{
    "receivingUserId": "1_robot_8",
    "exerciseType": 6
}
```

**预期日志**：
```
[INFO] 收到方向控制命令: stop
[INFO] 🛑 机器人已停止
```

---

## 🎯 关键优势

### ✅ 统一管理
- 一个节点处理所有功能
- 简化部署（只需启动一个节点）
- 减少资源占用

### ✅ 智能路由
- 根据 `message_location` 自动分发
- 两种功能完全独立
- 代码结构清晰

### ✅ 易于扩展
- 可轻松添加新功能（如 `robot_14`）
- 统一的消息处理框架
- 模块化设计

---

## 📊 代码统计

### 修改总结

| 文件 | 新增行数 | 修改内容 |
|------|---------|----------|
| `ws_nav_bridge_node.py` | ~150行 | 添加跟随控制功能 |
| `ws_nav_bridge_params.yaml` | ~3行 | 添加跟随脚本配置 |
| **总计** | **~153行** | |

### 功能对比

| 项目 | 之前方案 | 现在方案 |
|------|---------|----------|
| 节点数量 | 2个 | **1个** ✅ |
| 代码复杂度 | 中等 | **低** ✅ |
| 部署难度 | 需启动两个节点 | **单节点启动** ✅ |
| 消息路由 | 通过不同节点 | **单节点智能路由** ✅ |

---

## 🔍 与之前方案对比

### 之前方案（两个节点）

```bash
# 需要启动两个节点
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py         # robot_8
ros2 launch ws_nav_bridge ws_follow_control.launch.py    # robot_13
```

**问题**：
- ❌ 需要管理两个独立节点
- ❌ 部署复杂
- ❌ 资源占用多

### 现在方案（单节点）

```bash
# 只需启动一个节点
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py
```

**优势**：
- ✅ 单节点统一管理
- ✅ 部署简单
- ✅ 资源占用少
- ✅ 根据消息自动路由

---

## 📝 迁移指南

### 从旧方案迁移

如果之前已经部署了两节点方案：

1. **停止旧节点**：
```bash
# 停止robot_13独立节点（如果在运行）
pkill -f ws_follow_control_node
```

2. **使用新代码**：
```bash
cd ~/wheeltec_ros2
colcon build --packages-select ws_nav_bridge
source install/setup.bash
```

3. **启动新节点**：
```bash
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py
```

4. **消息格式不变**：
   - robot_13 消息格式完全相同
   - robot_8 消息格式完全相同
   - **无需修改前端代码**

---

## ⚠️ 注意事项

### 1. 功能互斥
- 跟随模式和导航模式**不能同时运行**
- 建议：先停止跟随(`flagType="0"`)，再启动导航

### 2. 脚本路径
- 确保 `follow_script_path` 配置正确
- 脚本必须有执行权限

### 3. 节点清理
- 节点关闭时会自动停止跟随进程
- 确保正常关闭节点（Ctrl+C）

---

## 🐛 常见问题

### Q1: 收不到robot_13消息？
**检查**：
- 确认消息包含 `"message_location": "robot_13"`
- 查看节点日志是否有 "🚶 收到robot_13跟随控制消息"

### Q2: 跟随脚本启动失败？
**检查**：
```bash
# 检查脚本权限
ls -l ~/wheeltec_ros2/start_uwb_and_usart.sh

# 添加执行权限
chmod +x ~/wheeltec_ros2/start_uwb_and_usart.sh

# 手动测试
./start_uwb_and_usart.sh
```

### Q3: robot_8功能不工作？
**检查**：
- 确认消息**没有** `message_location: "robot_13"`
- 或 `message_location: "robot_8"`
- 查看节点日志

---

## 🎉 总结

### ✅ 实现效果

- **单节点**：`ws_nav_bridge_node`
- **双功能**：robot_8 + robot_13
- **零修改**：前端代码无需修改
- **智能路由**：自动根据 `message_location` 分发

### 🚀 下一步

1. 编译并测试
2. 验证robot_13跟随功能
3. 验证robot_8导航功能
4. 部署到生产环境

---

**单节点，双功能，完美融合！** 🎊

