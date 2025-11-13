# WebSocket导航桥接节点 (ws_nav_bridge)

## 📖 简介

`ws_nav_bridge` 是一个ROS2节点，用于连接外部WebSocket服务器，接收导航目标点，并调用Nav2进行自主导航。

## 🏗️ 系统架构

```
┌────────────────────┐
│ 外部控制端 (网页/云) │
│ 发送目标点坐标 JSON │
└────────┬───────────┘
         │  WebSocket
         ▼
┌──────────────────────┐
│ ROS2 节点: ws_nav_bridge │
│ - 连接外部 WebSocket    │
│ - 接收坐标点(JSON)      │
│ - 调用 Nav2 action 客户端│
└──────────┬───────────┘
           │
           ▼
    ┌─────────────┐
    │   Nav2      │
    │  导航系统    │
    └─────────────┘
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip3 install websockets
```

### 2. 编译包

```bash
cd ~/wheeltec_ros2
colcon build --packages-select ws_nav_bridge
source install/setup.bash
```

### 3. 配置参数

编辑配置文件 `config/ws_nav_bridge_params.yaml`：

```yaml
ws_nav_bridge_node:
  ros__parameters:
    # 修改为你的机器人ID
    robot_id: "robot_001"
    
    # WebSocket服务器地址
    websocket_server: "ws://websocket.lovelyrobot.cn:8874"
    
    # 重连间隔（秒）
    reconnect_interval: 5.0
    
    # 坐标系
    frame_id: "map"
```

### 4. 启动节点

```bash
# 方法1: 使用默认参数
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py

# 方法2: 指定机器人ID
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py robot_id:=robot_002

# 方法3: 指定自定义参数文件
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py params_file:=/path/to/your/params.yaml
```

## 📡 WebSocket通信协议

### WebSocket连接URL

```
ws://websocket.lovelyrobot.cn:8874/websocket/{机器人id}
```

例如：`ws://websocket.lovelyrobot.cn:8874/websocket/robot_001`

### 消息格式

#### 1. 单点导航

**发送到机器人（外部 → ROS2）：**

```json
{
  "type": "navigate",
  "x": 1.0,
  "y": 2.0,
  "z": 0.0,
  "qx": 0.0,
  "qy": 0.0,
  "qz": 0.0,
  "qw": 1.0
}
```

或简化版本（只有位置，方向默认）：

```json
{
  "type": "navigate",
  "x": 1.0,
  "y": 2.0
}
```

#### 2. 多点导航

```json
{
  "type": "navigate",
  "waypoints": [
    {"x": 1.0, "y": 2.0, "qw": 1.0},
    {"x": 3.0, "y": 4.0, "qw": 1.0},
    {"x": 5.0, "y": 6.0, "qw": 1.0}
  ]
}
```

#### 3. 取消导航

```json
{
  "type": "cancel"
}
```

#### 4. 查询状态

```json
{
  "type": "status"
}
```

#### 5. 状态反馈

**机器人发送（ROS2 → 外部）：**

```json
{
  "type": "status",
  "robot_id": "robot_001",
  "status": "navigating",
  "message": "正在导航中...",
  "timestamp": 1234567890
}
```

状态类型：
- `connected`: 已连接
- `received`: 收到导航任务
- `navigating`: 正在导航
- `completed`: 导航完成
- `failed`: 导航失败
- `cancelled`: 导航已取消
- `error`: 错误
- `idle`: 空闲

## 🧪 测试

### 测试WebSocket连接

创建一个简单的Python测试脚本 `test_websocket.py`：

```python
#!/usr/bin/env python3
import asyncio
import websockets
import json

async def test_navigation():
    robot_id = "robot_001"
    uri = f"ws://websocket.lovelyrobot.cn:8874/websocket/{robot_id}"
    
    async with websockets.connect(uri) as websocket:
        print(f"✅ 已连接到 {uri}")
        
        # 接收连接确认
        response = await websocket.recv()
        print(f"收到: {response}")
        
        # 发送单点导航命令
        nav_cmd = {
            "type": "navigate",
            "x": 1.0,
            "y": 2.0,
            "qw": 1.0
        }
        await websocket.send(json.dumps(nav_cmd))
        print(f"发送: {nav_cmd}")
        
        # 接收状态更新
        while True:
            response = await websocket.recv()
            print(f"收到: {response}")
            
            data = json.loads(response)
            if data.get('status') in ['completed', 'failed']:
                break

if __name__ == "__main__":
    asyncio.run(test_navigation())
```

运行测试：

```bash
python3 test_websocket.py
```

### 使用网页测试

创建 `test_websocket.html`：

```html
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>WebSocket导航测试</title>
</head>
<body>
    <h1>WebSocket导航测试</h1>
    
    <div>
        <label>机器人ID: <input type="text" id="robotId" value="robot_001"></label>
        <button onclick="connect()">连接</button>
        <button onclick="disconnect()">断开</button>
    </div>
    
    <div>
        <h3>单点导航</h3>
        <label>X: <input type="number" id="x" value="1.0" step="0.1"></label>
        <label>Y: <input type="number" id="y" value="2.0" step="0.1"></label>
        <button onclick="sendNavigate()">发送</button>
    </div>
    
    <div>
        <h3>控制</h3>
        <button onclick="cancelNav()">取消导航</button>
        <button onclick="queryStatus()">查询状态</button>
    </div>
    
    <div>
        <h3>日志</h3>
        <textarea id="log" rows="20" cols="80" readonly></textarea>
    </div>

    <script>
        let ws = null;
        
        function log(message) {
            const logArea = document.getElementById('log');
            logArea.value += new Date().toLocaleTimeString() + ' - ' + message + '\n';
            logArea.scrollTop = logArea.scrollHeight;
        }
        
        function connect() {
            const robotId = document.getElementById('robotId').value;
            const url = `ws://websocket.lovelyrobot.cn:8874/websocket/${robotId}`;
            
            ws = new WebSocket(url);
            
            ws.onopen = () => {
                log('✅ WebSocket连接成功');
            };
            
            ws.onmessage = (event) => {
                log('收到: ' + event.data);
            };
            
            ws.onerror = (error) => {
                log('❌ 错误: ' + error);
            };
            
            ws.onclose = () => {
                log('❌ WebSocket连接已关闭');
            };
        }
        
        function disconnect() {
            if (ws) {
                ws.close();
                ws = null;
            }
        }
        
        function sendNavigate() {
            if (!ws) {
                alert('请先连接WebSocket');
                return;
            }
            
            const x = parseFloat(document.getElementById('x').value);
            const y = parseFloat(document.getElementById('y').value);
            
            const cmd = {
                type: 'navigate',
                x: x,
                y: y,
                qw: 1.0
            };
            
            ws.send(JSON.stringify(cmd));
            log('发送: ' + JSON.stringify(cmd));
        }
        
        function cancelNav() {
            if (!ws) {
                alert('请先连接WebSocket');
                return;
            }
            
            const cmd = {type: 'cancel'};
            ws.send(JSON.stringify(cmd));
            log('发送: ' + JSON.stringify(cmd));
        }
        
        function queryStatus() {
            if (!ws) {
                alert('请先连接WebSocket');
                return;
            }
            
            const cmd = {type: 'status'};
            ws.send(JSON.stringify(cmd));
            log('发送: ' + JSON.stringify(cmd));
        }
    </script>
</body>
</html>
```

## 🔧 故障排查

### 1. WebSocket连接失败

```bash
# 检查网络连接
ping websocket.lovelyrobot.cn

# 检查端口是否开放
telnet websocket.lovelyrobot.cn 8874
```

### 2. Nav2 action服务器不可用

确保Nav2已经启动：

```bash
# 检查action服务器
ros2 action list

# 应该看到 /navigate_to_pose
```

启动Nav2：

```bash
ros2 launch nav2_bringup navigation_launch.py
```

### 3. 查看节点日志

```bash
# 查看节点日志
ros2 node info /ws_nav_bridge_node

# 查看详细日志
ros2 run ws_nav_bridge ws_nav_bridge_node --ros-args --log-level debug
```

### 4. 检查参数

```bash
# 查看所有参数
ros2 param list /ws_nav_bridge_node

# 查看特定参数
ros2 param get /ws_nav_bridge_node robot_id
ros2 param get /ws_nav_bridge_node websocket_server
```

## 📚 依赖项

- ROS2 Humble
- Python 3
- websockets (Python库)
- Nav2

## 🔗 相关链接

- WebSocket服务器: `ws://websocket.lovelyrobot.cn:8874`
- MQTT服务器: `tcp://mqtt.lovelyrobot.cn:1883` (备用)

## 📝 注意事项

1. **机器人ID必须唯一**：每个机器人需要有唯一的ID
2. **坐标系一致**：确保发送的坐标点在正确的坐标系（默认是`map`）
3. **Nav2必须运行**：导航功能依赖Nav2，确保Nav2已启动
4. **网络稳定性**：WebSocket需要稳定的网络连接，断线会自动重连

## 🎯 使用场景

- 远程控制机器人导航
- 云端调度多机器人
- 网页端控制机器人
- 移动端APP控制机器人

## 📄 许可证

Apache-2.0

---

**开发者**: Wheeltec  
**版本**: 1.0.0  
**更新日期**: 2024

