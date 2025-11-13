# robot_13 快速参考卡 🚀

## 一句话功能
**WebSocket控制机器人在遥控模式和UWB跟随模式之间切换**

---

## 🎯 快速启动

```bash
# 1. 编译（首次）
cd ~/wheeltec_ros2
colcon build --packages-select ws_nav_bridge
source install/setup.bash

# 2. 启动跟随控制节点
./start_follow_control.sh

# 3. 停止
./start_follow_control.sh stop
```

---

## 📡 消息格式

### 切换到跟随模式
```json
{
    "message_location": "robot_13",
    "receivingUserId": "1_robot_8",
    "flag": true,
    "flagType": "1",
    "sentTime": "2025-10-24 14:00:00"
}
```

### 切换到遥控模式
```json
{
    "message_location": "robot_13",
    "receivingUserId": "1_robot_8",
    "flag": true,
    "flagType": "0",
    "sentTime": "2025-10-24 14:00:00"
}
```

---

## 🔑 关键字段

| 字段 | 值 | 说明 |
|------|-----|------|
| `message_location` | `"robot_13"` | ⭐ 必须！标识跟随控制频道 |
| `flagType` | `"0"` | 遥控模式 |
| `flagType` | `"1"` | 跟随模式（启动UWB） |

---

## 🎮 工作流程

```
flagType="1" 
    ↓
停止机器人
    ↓
执行: ./start_uwb_and_usart.sh
    ↓
启动UWB跟随节点
    ↓
机器人开始跟随

flagType="0"
    ↓
执行: ./start_uwb_and_usart.sh stop
    ↓
停止UWB跟随节点
    ↓
机器人停止
    ↓
切换到遥控模式
```

---

## ✅ 验证运行

```bash
# 检查跟随控制节点
ros2 node list | grep follow
# 输出: /ws_follow_control

# 检查UWB节点（跟随模式时）
ros2 node list | grep uwb
# 输出: /uwb_follower
#       /stm32_usart_node
```

---

## 🔧 配置文件

```
src/ws_nav_bridge/config/ws_follow_control_params.yaml
```

关键参数：
- `robot_id`: `robot_13`
- `follow_script_path`: UWB跟随脚本路径
- `websocket_server`: WebSocket服务器地址

---

## 🐛 快速调试

```bash
# 手动测试跟随脚本
cd ~/wheeltec_ros2
./start_uwb_and_usart.sh        # 启动
./start_uwb_and_usart.sh stop   # 停止

# 查看节点日志
ros2 node info /ws_follow_control

# 监控速度命令
ros2 topic echo /cmd_vel
```

---

## ⚠️ 注意事项

1. ✅ 跟随脚本必须有执行权限
2. ✅ 确保 `uwb_follower_ros2` 和 `stm32_usart_ros2` 已编译
3. ⚠️ 跟随模式和导航模式不能同时运行
4. 🔄 节点关闭时自动停止跟随进程

---

## 🆚 robot_8 vs robot_13

| 频道 | 功能 | 消息标识 |
|------|------|----------|
| **robot_8** | 导航、速度控制 | `receivingUserId: "1_robot_8"` |
| **robot_13** | 跟随模式切换 | `message_location: "robot_13"` |

**可以同时运行，互不干扰！** ✨

---

## 📞 紧急停止

```bash
# 停止跟随控制节点
pkill -f ws_follow_control_node

# 停止UWB跟随
pkill -f uwb_follower
pkill -f stm32_usart
```

---

## 🎊 状态反馈

节点会返回状态消息：

| status | 说明 |
|--------|------|
| `connected` | WebSocket已连接 |
| `following` | 跟随模式运行中 |
| `remote_control` | 遥控模式 |
| `error` | 出错 |

---

**完整文档**: [WebSocket跟随控制使用指南.md](WebSocket跟随控制使用指南.md)



