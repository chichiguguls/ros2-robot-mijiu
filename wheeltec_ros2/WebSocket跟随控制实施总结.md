# WebSocket跟随控制功能实施总结 (robot_13)

## 📋 项目概述

为wheeltec机器人添加了WebSocket跟随控制功能，允许通过WebSocket消息在**遥控模式**和**UWB跟随模式**之间无缝切换。

---

## ✅ 已完成的工作

### 1. 核心功能实现

#### 📁 新增文件

| 文件 | 功能 | 位置 |
|------|------|------|
| `ws_follow_control_node.py` | 跟随控制核心节点 | `src/ws_nav_bridge/ws_nav_bridge/` |
| `ws_follow_control.launch.py` | Launch启动文件 | `src/ws_nav_bridge/launch/` |
| `ws_follow_control_params.yaml` | 参数配置文件 | `src/ws_nav_bridge/config/` |
| `start_follow_control.sh` | 快速启动脚本 | `根目录` |
| `test_follow_control.sh` | 功能测试脚本 | `根目录` |

#### 📝 文档

| 文档 | 内容 | 位置 |
|------|------|------|
| `WebSocket跟随控制使用指南.md` | 完整使用文档 | `src/ws_nav_bridge/` |
| `robot_13快速参考.md` | 快速参考卡 | `src/ws_nav_bridge/` |
| `WebSocket跟随控制实施总结.md` | 本文档 | `根目录` |

#### 🔧 修改文件

| 文件 | 修改内容 |
|------|----------|
| `setup.py` | 添加 `ws_follow_control_node` 入口点 |

---

### 2. 功能特性

#### ✨ 核心功能

1. **WebSocket连接管理**
   - 连接到 `ws://websocket.lovelyrobot.cn:8874/webSocket/robot_13`
   - 自动重连机制
   - 断线5秒后自动重连

2. **模式切换控制**
   - `flagType="0"` → 遥控模式（停止跟随）
   - `flagType="1"` → 跟随模式（启动UWB跟随）

3. **UWB跟随集成**
   - 自动调用 `start_uwb_and_usart.sh` 启动跟随
   - 自动启动 `uwb_follower_ros2` 节点
   - 自动启动 `stm32_usart_ros2` 节点
   - 模式切换时自动停止跟随进程

4. **安全保护**
   - 模式切换前自动停止机器人
   - 节点关闭时自动清理跟随进程
   - 进程监控和强制终止机制

5. **状态反馈**
   - 实时推送连接状态
   - 模式切换状态反馈
   - 错误信息报告

---

### 3. 系统架构

```
┌─────────────────────────────────────────────┐
│          WebSocket服务器                     │
│   ws://websocket.lovelyrobot.cn:8874       │
└────────────┬──────────────┬─────────────────┘
             │              │
       robot_8 频道    robot_13 频道
             │              │
             ▼              ▼
  ┌──────────────┐  ┌──────────────────┐
  │ 导航控制     │  │ 跟随控制         │
  │ (已有功能)   │  │ (新增功能)       │
  └──────────────┘  └──────────────────┘
                            │
                            ├─→ flagType=0 → 遥控模式
                            │
                            └─→ flagType=1 → 启动脚本
                                    │
                      ┌─────────────┴─────────────┐
                      │ start_uwb_and_usart.sh   │
                      └─────────────┬─────────────┘
                                    │
                      ┌─────────────┴─────────────┐
                      │                           │
                      ▼                           ▼
            ┌──────────────────┐    ┌──────────────────┐
            │ uwb_follower_ros2│    │ stm32_usart_ros2 │
            └──────────────────┘    └──────────────────┘
                      │                           │
                      └───────────┬───────────────┘
                                  ▼
                           ┌──────────────┐
                           │   /cmd_vel   │
                           │  (速度控制)  │
                           └──────────────┘
```

---

## 📡 消息协议

### robot_13 消息格式

```json
{
    "message_location": "robot_13",          // ⭐ 必须！
    "receivingUserId": "1_robot_8",          // 目标机器人ID
    "sentTime": "2025-10-24 13:36:47",
    "flag": true,                             // 开关标志
    "message": "",                            // 预留
    "flagType": "0",                          // ⭐ 控制类型
    "port": "8874",
    "url": "/webSocketApi/webSocketApiController/sendInfoJSON"
}
```

### flagType 定义

| flagType | 模式 | 动作 |
|----------|------|------|
| `"0"` | 🎮 遥控模式 | 停止跟随，停止机器人 |
| `"1"` | 🚶 跟随模式 | 启动UWB跟随脚本 |

---

## 🎯 功能对比：robot_8 vs robot_13

| 项目 | robot_8 (导航控制) | robot_13 (跟随控制) |
|------|-------------------|---------------------|
| **WebSocket频道** | `/webSocket/1_robot_8` | `/webSocket/robot_13` |
| **消息标识** | `receivingUserId` | `message_location` |
| **控制字段** | `exerciseType` | `flagType` |
| **主要功能** | 单点/多点导航<br>速度控制 | 遥控/跟随模式切换 |
| **控制命令** | 0:单点 1:多点<br>2:前进 3:后退<br>4:左转 5:右转 6:停止 | 0:遥控模式<br>1:跟随模式 |
| **是否可同时运行** | ✅ 可以（功能隔离） | ✅ 可以（功能隔离） |

---

## 🚀 使用流程

### 完整启动流程

```bash
# 终端1: 启动底盘
cd ~/wheeltec_ros2
source install/setup.bash
ros2 launch turn_on_wheeltec_robot turn_on_wheeltec_robot.launch.py

# 终端2: 启动robot_8导航节点（可选）
cd ~/wheeltec_ros2
source install/setup.bash
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py

# 终端3: 启动robot_13跟随控制节点
cd ~/wheeltec_ros2
./start_follow_control.sh
```

### 控制流程

1. **切换到跟随模式**
   ```json
   {"message_location": "robot_13", "flagType": "1"}
   ```
   - → 停止机器人
   - → 执行 `./start_uwb_and_usart.sh`
   - → 机器人开始跟随UWB标签

2. **切换到遥控模式**
   ```json
   {"message_location": "robot_13", "flagType": "0"}
   ```
   - → 执行 `./start_uwb_and_usart.sh stop`
   - → 停止UWB跟随节点
   - → 机器人停止
   - → 可通过robot_8发送控制命令

---

## 🔧 配置参数

### 关键参数说明

```yaml
ws_follow_control:
  ros__parameters:
    robot_id: 'robot_13'                    # WebSocket频道ID
    websocket_server: 'ws://websocket.lovelyrobot.cn:8874'
    follow_script_path: '/home/wheeltec/wheeltec_ros2/start_uwb_and_usart.sh'
    reconnect_interval: 5.0                 # 重连间隔（秒）
    linear_speed: 0.3                       # 遥控模式线速度
    angular_speed: 0.5                      # 遥控模式角速度
```

---

## 📊 测试验证

### 自动化测试

```bash
cd ~/wheeltec_ros2
./test_follow_control.sh
```

测试项目：
- ✅ 环境文件检查
- ✅ 功能包编译检查
- ✅ 配置文件完整性
- ✅ Python依赖
- ✅ 节点启动测试
- ✅ 跟随脚本测试

### 手动测试

```bash
# 1. 检查节点运行
ros2 node list | grep follow

# 2. 测试跟随脚本
./start_uwb_and_usart.sh
ros2 node list | grep uwb        # 应看到uwb节点
./start_uwb_and_usart.sh stop

# 3. 监控速度命令
ros2 topic echo /cmd_vel

# 4. 查看节点日志
ros2 node info /ws_follow_control
```

---

## 🐛 故障排查

### 常见问题

#### 1. 节点启动失败
**症状**：`ros2 run ws_nav_bridge ws_follow_control_node` 无响应

**排查**：
```bash
# 检查编译
cd ~/wheeltec_ros2
colcon build --packages-select ws_nav_bridge
source install/setup.bash

# 检查可执行文件
ros2 pkg executables ws_nav_bridge
```

#### 2. WebSocket连接失败
**症状**：日志显示 `❌ WebSocket连接失败`

**排查**：
- 检查网络连接
- 验证服务器地址
- 查看防火墙设置

#### 3. 跟随脚本无法启动
**症状**：flagType=1 后跟随未启动

**排查**：
```bash
# 检查脚本权限
ls -l ~/wheeltec_ros2/start_uwb_and_usart.sh
chmod +x ~/wheeltec_ros2/start_uwb_and_usart.sh

# 手动测试脚本
./start_uwb_and_usart.sh

# 检查依赖节点是否编译
ros2 pkg list | grep uwb
ros2 pkg list | grep stm32
```

#### 4. 跟随模式停不下来
**症状**：flagType=0 后跟随仍在运行

**手动停止**：
```bash
./start_uwb_and_usart.sh stop
pkill -f uwb_follower
pkill -f stm32_usart
```

---

## 📝 代码实现要点

### 核心类：WebSocketFollowControl

```python
class WebSocketFollowControl(Node):
    """WebSocket跟随控制节点"""
    
    # 关键方法
    - _handle_message()          # 处理WebSocket消息
    - _handle_follow_mode()      # 处理跟随模式
    - _handle_remote_control_mode()  # 处理遥控模式
    - _start_follow_script()     # 启动跟随脚本
    - _stop_follow_mode()        # 停止跟随模式
    - _send_status()             # 发送状态反馈
```

### 进程管理

```python
# 启动跟随脚本
self.follow_process = subprocess.Popen(
    [self.follow_script_path],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    start_new_session=True  # 创建新进程组
)

# 停止跟随（优雅终止 + 强制终止）
subprocess.run([self.follow_script_path, 'stop'], timeout=5)
os.killpg(os.getpgid(self.follow_process.pid), signal.SIGTERM)
```

---

## 🎉 功能优势

### ✅ 主要优点

1. **双频道隔离设计**
   - robot_8和robot_13功能完全独立
   - 可同时运行，互不干扰
   - 清晰的职责分工

2. **自动化管理**
   - 跟随脚本自动启动/停止
   - 进程生命周期完全托管
   - 异常情况自动清理

3. **安全可靠**
   - 模式切换前自动停止机器人
   - 多层次进程终止机制
   - 节点关闭时自动清理

4. **易于使用**
   - 一键启动/停止脚本
   - 详细的日志输出
   - 实时状态反馈

5. **完善的文档**
   - 使用指南
   - 快速参考
   - 测试脚本
   - 故障排查

---

## 📦 交付清单

### ✅ 代码文件
- [x] `ws_follow_control_node.py` - 核心节点
- [x] `ws_follow_control.launch.py` - Launch文件
- [x] `ws_follow_control_params.yaml` - 配置文件
- [x] `setup.py` - 更新入口点

### ✅ 脚本文件
- [x] `start_follow_control.sh` - 启动脚本
- [x] `test_follow_control.sh` - 测试脚本

### ✅ 文档文件
- [x] `WebSocket跟随控制使用指南.md` - 完整文档
- [x] `robot_13快速参考.md` - 快速参考
- [x] `WebSocket跟随控制实施总结.md` - 本文档

---

## 🔜 后续优化建议

### 可选功能增强

1. **跟随参数动态调整**
   - 通过WebSocket动态调整跟随距离
   - 动态调整跟随速度

2. **状态监控增强**
   - 定期上报跟随状态
   - 上报UWB信号强度
   - 上报跟随距离

3. **多模式扩展**
   - 添加"巡航模式"
   - 添加"护航模式"
   - 自定义模式支持

4. **安全功能**
   - 跟随超时保护
   - 信号丢失自动停止
   - 碰撞预警

---

## 📞 技术支持

### 项目信息
- **功能包**：`ws_nav_bridge`
- **节点名**：`ws_follow_control`
- **频道ID**：`robot_13`

### 相关文件路径
```
wheeltec_ros2/
├── src/ws_nav_bridge/
│   ├── ws_nav_bridge/
│   │   ├── ws_follow_control_node.py       # 核心节点
│   │   └── ws_nav_bridge_node.py           # robot_8节点
│   ├── launch/
│   │   └── ws_follow_control.launch.py     # Launch文件
│   ├── config/
│   │   └── ws_follow_control_params.yaml   # 配置文件
│   ├── WebSocket跟随控制使用指南.md
│   └── robot_13快速参考.md
├── start_uwb_and_usart.sh                  # UWB跟随脚本
├── start_follow_control.sh                 # 启动脚本
└── test_follow_control.sh                  # 测试脚本
```

---

## 🎊 总结

### 完成情况：✅ 100%

已成功为wheeltec机器人添加了完整的WebSocket跟随控制功能：

- ✅ **robot_13频道独立运行**
- ✅ **遥控/跟随模式无缝切换**
- ✅ **UWB跟随脚本自动管理**
- ✅ **完善的文档和测试**
- ✅ **与robot_8功能完全兼容**

### 开始使用

```bash
# 1. 编译
cd ~/wheeltec_ros2
colcon build --packages-select ws_nav_bridge
source install/setup.bash

# 2. 测试
./test_follow_control.sh

# 3. 启动
./start_follow_control.sh

# 4. 发送控制命令（通过WebSocket）
# flagType="1" - 启动跟随
# flagType="0" - 停止跟随
```

---

**实施完成！祝使用愉快！** 🎉🚀



