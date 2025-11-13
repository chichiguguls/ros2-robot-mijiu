# WebSocket导航桥接节点 - 使用指南

## 📚 目录

1. [快速开始](#快速开始)
2. [详细配置](#详细配置)
3. [通信协议](#通信协议)
4. [测试方法](#测试方法)
5. [常见问题](#常见问题)
6. [高级用法](#高级用法)

---

## 🚀 快速开始

### 步骤1: 安装依赖

**Linux/Mac:**
```bash
cd ~/wheeltec_ros2/src/ws_nav_bridge
chmod +x scripts/install_dependencies.sh
./scripts/install_dependencies.sh
```

**Windows:**
```cmd
cd D:\ros2机器人\wheeltec_ros2\src\ws_nav_bridge\scripts
install_dependencies.bat
```

### 步骤2: 编译包

```bash
cd ~/wheeltec_ros2
colcon build --packages-select ws_nav_bridge
source install/setup.bash
```

### 步骤3: 修改配置

编辑 `config/ws_nav_bridge_params.yaml`，修改机器人ID：

```yaml
ws_nav_bridge_node:
  ros__parameters:
    robot_id: "robot_001"  # 改成你的机器人ID
```

### 步骤4: 启动节点

**方法1: 使用快速启动脚本（推荐）**
```bash
cd ~/wheeltec_ros2
chmod +x src/ws_nav_bridge/scripts/quick_start.sh
./src/ws_nav_bridge/scripts/quick_start.sh robot_001
```

**方法2: 使用launch文件**
```bash
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py robot_id:=robot_001
```

**方法3: 直接运行节点**
```bash
ros2 run ws_nav_bridge ws_nav_bridge_node --ros-args -p robot_id:=robot_001
```

---

## ⚙️ 详细配置

### 配置文件说明

`config/ws_nav_bridge_params.yaml`:

```yaml
ws_nav_bridge_node:
  ros__parameters:
    # 机器人唯一标识符
    # 用于构建WebSocket URL: ws://server/websocket/{robot_id}
    robot_id: "robot_001"
    
    # WebSocket服务器地址
    # 格式: ws://域名:端口 或 wss://域名:端口（安全连接）
    websocket_server: "ws://websocket.lovelyrobot.cn:8874"
    
    # 重连间隔（秒）
    # 当WebSocket连接断开后，多久尝试重新连接
    reconnect_interval: 5.0
    
    # 导航坐标系
    # 通常是 "map" 或 "odom"
    frame_id: "map"
```

### 运行时修改参数

```bash
# 查看当前参数
ros2 param list /ws_nav_bridge_node

# 获取特定参数
ros2 param get /ws_nav_bridge_node robot_id

# 设置参数（运行时）
ros2 param set /ws_nav_bridge_node reconnect_interval 10.0
```

---

## 📡 通信协议

### WebSocket URL格式

```
ws://websocket.lovelyrobot.cn:8874/websocket/{机器人ID}
```

示例：
- `ws://websocket.lovelyrobot.cn:8874/websocket/robot_001`
- `ws://websocket.lovelyrobot.cn:8874/websocket/robot_002`

### 消息类型

#### 1. 导航命令（外部 → 机器人）

##### 单点导航

```json
{
  "type": "navigate",
  "x": 1.5,
  "y": 2.3,
  "z": 0.0,
  "qx": 0.0,
  "qy": 0.0,
  "qz": 0.707,
  "qw": 0.707
}
```

**参数说明：**
- `type`: 消息类型，固定为 "navigate"
- `x`, `y`, `z`: 目标位置坐标（米）
- `qx`, `qy`, `qz`, `qw`: 目标姿态四元数（可选，默认为 (0,0,0,1)）

**简化版本（只指定位置）：**
```json
{
  "type": "navigate",
  "x": 1.5,
  "y": 2.3
}
```

##### 多点导航

```json
{
  "type": "navigate",
  "waypoints": [
    {"x": 1.0, "y": 2.0, "qw": 1.0},
    {"x": 3.0, "y": 4.0, "qz": 0.707, "qw": 0.707},
    {"x": 5.0, "y": 6.0, "qw": 1.0}
  ]
}
```

**特点：**
- 机器人会依次导航到每个点
- 如果某个点导航失败，会停止后续导航
- 每个点的格式与单点导航相同

#### 2. 取消导航（外部 → 机器人）

```json
{
  "type": "cancel"
}
```

**功能：** 取消当前正在执行的导航任务

#### 3. 状态查询（外部 → 机器人）

```json
{
  "type": "status"
}
```

**功能：** 查询机器人当前状态

#### 4. 状态反馈（机器人 → 外部）

```json
{
  "type": "status",
  "robot_id": "robot_001",
  "status": "navigating",
  "message": "正在导航中...",
  "timestamp": 1234567890
}
```

**状态类型：**
- `connected`: 机器人已连接到WebSocket服务器
- `received`: 收到导航任务
- `navigating`: 正在导航中
- `completed`: 导航完成
- `failed`: 导航失败
- `cancelled`: 导航已取消
- `error`: 发生错误
- `idle`: 空闲状态

---

## 🧪 测试方法

### 方法1: 使用Python测试脚本

```bash
cd ~/wheeltec_ros2/src/ws_nav_bridge/examples
python3 test_websocket_client.py
```

**交互式菜单：**
```
==================================================
请选择操作：
1. 发送单点导航命令
2. 发送多点导航命令
3. 取消导航
4. 查询状态
5. 退出
==================================================
```

**快速测试模式：**
```bash
python3 test_websocket_client.py --quick
```

### 方法2: 使用网页测试

1. 打开 `examples/test_websocket.html`
2. 输入机器人ID
3. 点击"连接"
4. 输入目标坐标
5. 点击"发送导航命令"

### 方法3: 使用命令行工具

**使用wscat（需要安装）：**

```bash
# 安装wscat
npm install -g wscat

# 连接
wscat -c ws://websocket.lovelyrobot.cn:8874/websocket/robot_001

# 发送命令（连接后）
{"type":"navigate","x":1.0,"y":2.0}
```

**使用Python websockets库：**

```python
import asyncio
import websockets
import json

async def test():
    uri = "ws://websocket.lovelyrobot.cn:8874/websocket/robot_001"
    async with websockets.connect(uri) as ws:
        # 发送导航命令
        cmd = {"type": "navigate", "x": 1.0, "y": 2.0}
        await ws.send(json.dumps(cmd))
        
        # 接收响应
        response = await ws.recv()
        print(response)

asyncio.run(test())
```

---

## ❓ 常见问题

### Q1: WebSocket连接失败

**现象：**
```
WebSocket连接失败: [Errno 111] Connection refused
```

**解决方法：**
1. 检查网络连接：`ping websocket.lovelyrobot.cn`
2. 检查端口是否开放：`telnet websocket.lovelyrobot.cn 8874`
3. 检查防火墙设置
4. 确认服务器地址和端口正确

### Q2: Nav2 action服务器不可用

**现象：**
```
Nav2 action服务器不可用
```

**解决方法：**
1. 确认Nav2已启动：
   ```bash
   ros2 action list | grep navigate_to_pose
   ```
2. 启动Nav2：
   ```bash
   ros2 launch nav2_bringup navigation_launch.py
   ```

### Q3: 导航目标被拒绝

**现象：**
```
导航目标被拒绝
```

**可能原因：**
- 目标点在障碍物上
- 目标点超出地图范围
- Nav2配置问题

**解决方法：**
1. 在RViz中检查目标点位置
2. 确认地图已正确加载
3. 检查Nav2参数配置

### Q4: 机器人不移动

**检查清单：**
1. Nav2是否正常运行
2. 底盘驱动是否启动
3. 是否有急停或安全保护
4. 查看 `/cmd_vel` 话题是否有数据：
   ```bash
   ros2 topic echo /cmd_vel
   ```

### Q5: WebSocket频繁断线重连

**可能原因：**
- 网络不稳定
- 服务器负载过高
- 防火墙干扰

**解决方法：**
1. 增加重连间隔：
   ```yaml
   reconnect_interval: 10.0
   ```
2. 检查网络质量
3. 使用有线网络代替WiFi

---

## 🔧 高级用法

### 1. 与其他节点集成

**订阅导航状态：**

```python
import rclpy
from rclpy.node import Node
from nav2_msgs.action import NavigateToPose

class NavStatusMonitor(Node):
    def __init__(self):
        super().__init__('nav_status_monitor')
        # 监听导航状态
        self.subscription = self.create_subscription(
            # 根据实际情况订阅相关话题
            # ...
        )
```

### 2. 自定义WebSocket消息处理

修改 `ws_nav_bridge_node.py` 中的 `_handle_message` 方法，添加自定义消息类型：

```python
async def _handle_message(self, message: str):
    data = json.loads(message)
    msg_type = data.get('type', 'navigate')
    
    if msg_type == 'custom_command':
        # 处理自定义命令
        await self._handle_custom_command(data)
```

### 3. 添加认证

在连接WebSocket时添加认证头：

```python
async with websockets.connect(
    self.ws_url,
    extra_headers={
        'Authorization': 'Bearer YOUR_TOKEN'
    }
) as websocket:
    # ...
```

### 4. 使用SSL/TLS加密连接

修改配置使用 `wss://` 协议：

```yaml
websocket_server: "wss://websocket.lovelyrobot.cn:8875"
```

### 5. 多机器人协调

每个机器人使用不同的ID：

```bash
# 机器人1
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py robot_id:=robot_001

# 机器人2
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py robot_id:=robot_002

# 机器人3
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py robot_id:=robot_003
```

### 6. 日志级别调整

```bash
# 调试模式（详细日志）
ros2 run ws_nav_bridge ws_nav_bridge_node --ros-args --log-level debug

# 警告模式（只显示警告和错误）
ros2 run ws_nav_bridge ws_nav_bridge_node --ros-args --log-level warn
```

---

## 📊 性能优化

### 1. 减少日志输出

在生产环境中，减少不必要的日志：

```python
# 注释掉调试日志
# self.get_logger().debug(...)
```

### 2. 调整WebSocket参数

```python
async with websockets.connect(
    self.ws_url,
    ping_interval=20,      # ping间隔
    ping_timeout=10,       # ping超时
    max_size=10**6,        # 最大消息大小
    compression=None       # 禁用压缩以提高性能
) as websocket:
```

### 3. 异步处理优化

对于耗时操作，使用异步处理避免阻塞。

---

## 🔐 安全建议

1. **使用加密连接**: 生产环境建议使用 `wss://` 协议
2. **添加认证**: 实现Token或密钥认证机制
3. **限制访问**: 使用防火墙限制WebSocket端口访问
4. **输入验证**: 验证接收到的坐标数据合法性
5. **日志脱敏**: 避免在日志中输出敏感信息

---

## 📞 技术支持

- **问题反馈**: 提交Issue到项目仓库
- **邮件支持**: user@example.com
- **文档**: 查看 [README.md](README.md)

---

**最后更新**: 2024-10-13

