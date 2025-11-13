# WebSocket导航桥接节点 - 快速参考

## 🚀 一键启动

```bash
cd ~/wheeltec_ros2
./src/ws_nav_bridge/scripts/quick_start.sh robot_001
```

---

## 📡 WebSocket URL

```
ws://websocket.lovelyrobot.cn:8874/websocket/{机器人ID}
```

---

## 📨 消息格式速查

### 单点导航
```json
{"type": "navigate", "x": 1.0, "y": 2.0}
```

### 多点导航
```json
{
  "type": "navigate",
  "waypoints": [
    {"x": 1.0, "y": 2.0},
    {"x": 3.0, "y": 4.0}
  ]
}
```

### 取消导航
```json
{"type": "cancel"}
```

### 查询状态
```json
{"type": "status"}
```

---

## 🔧 常用命令

### 编译
```bash
colcon build --packages-select ws_nav_bridge
```

### 启动
```bash
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py robot_id:=robot_001
```

### 查看节点
```bash
ros2 node list | grep ws_nav_bridge
```

### 查看参数
```bash
ros2 param list /ws_nav_bridge_node
```

### 查看日志
```bash
ros2 node info /ws_nav_bridge_node
```

---

## 🧪 测试

### Python测试
```bash
cd src/ws_nav_bridge/examples
python3 test_websocket_client.py
```

### 网页测试
```
打开: examples/test_websocket.html
```

---

## ⚙️ 配置文件

**位置**: `config/ws_nav_bridge_params.yaml`

```yaml
ws_nav_bridge_node:
  ros__parameters:
    robot_id: "robot_001"
    websocket_server: "ws://websocket.lovelyrobot.cn:8874"
    reconnect_interval: 5.0
    frame_id: "map"
```

---

## 🐛 故障排查

### WebSocket连接失败
```bash
ping websocket.lovelyrobot.cn
telnet websocket.lovelyrobot.cn 8874
```

### Nav2不可用
```bash
ros2 action list | grep navigate_to_pose
```

### 查看详细日志
```bash
ros2 run ws_nav_bridge ws_nav_bridge_node --ros-args --log-level debug
```

---

## 📞 快速联系

- **文档**: [README.md](README.md)
- **详细指南**: [USAGE_GUIDE.md](USAGE_GUIDE.md)
- **项目总结**: [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)

