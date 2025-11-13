# 如何修改机器人ID

## 📍 机器人ID配置文件位置

**Linux:**
```
/home/wheeltec/wheeltec_ros2/src/turn_on_wheeltec_robot/config/robot_id.yaml
```

**Windows:**
```
D:\ros2机器人\wheeltec_ros2\src\turn_on_wheeltec_robot\config\robot_id.yaml
```

---

## ✏️ 修改方法

### 方法1: 直接编辑配置文件（推荐）

**Linux:**

```bash
# 使用nano编辑器
nano /home/wheeltec/wheeltec_ros2/src/turn_on_wheeltec_robot/config/robot_id.yaml

# 或使用vim
vim /home/wheeltec/wheeltec_ros2/src/turn_on_wheeltec_robot/config/robot_id.yaml

# 或使用gedit（图形界面）
gedit /home/wheeltec/wheeltec_ros2/src/turn_on_wheeltec_robot/config/robot_id.yaml
```

**Windows:**

```cmd
# 使用记事本
notepad src\turn_on_wheeltec_robot\config\robot_id.yaml

# 或使用VS Code
code src\turn_on_wheeltec_robot\config\robot_id.yaml
```

**修改内容:**

```yaml
robot_config:
  # 修改这里！改成你的机器人ID
  robot_id: "1_robot_8"  # 改成 "1_robot_9", "2_robot_1" 等
  
  robot_name: "Wheeltec Robot 8"
  robot_type: "wheeltec"
  websocket_server: "ws://websocket.lovelyrobot.cn:8874"
  mqtt_server: "tcp://mqtt.lovelyrobot.cn:1883"
```

**保存文件：**
- nano: `Ctrl + O`, 然后 `Enter`, 然后 `Ctrl + X`
- vim: 按 `Esc`, 输入 `:wq`, 按 `Enter`
- 记事本/VS Code: `Ctrl + S`

---

### 方法2: 使用命令行快速修改

**Linux:**

```bash
# 一键修改机器人ID为 1_robot_8
sed -i 's/robot_id: .*/robot_id: "1_robot_8"/' \
  /home/wheeltec/wheeltec_ros2/src/turn_on_wheeltec_robot/config/robot_id.yaml

# 修改为其他ID，例如 2_robot_5
sed -i 's/robot_id: .*/robot_id: "2_robot_5"/' \
  /home/wheeltec/wheeltec_ros2/src/turn_on_wheeltec_robot/config/robot_id.yaml
```

---

### 方法3: 使用脚本创建配置文件

**Linux:**

```bash
# 创建配置生成脚本
cat > /tmp/set_robot_id.sh << 'EOF'
#!/bin/bash

# 提示用户输入机器人ID
read -p "请输入机器人ID (例如: 1_robot_8): " ROBOT_ID

# 配置文件路径
CONFIG_FILE="/home/wheeltec/wheeltec_ros2/src/turn_on_wheeltec_robot/config/robot_id.yaml"

# 创建配置文件
cat > "$CONFIG_FILE" << EOL
# 机器人ID配置文件
robot_config:
  robot_id: "$ROBOT_ID"
  robot_name: "Wheeltec Robot"
  robot_type: "wheeltec"
  websocket_server: "ws://websocket.lovelyrobot.cn:8874"
  mqtt_server: "tcp://mqtt.lovelyrobot.cn:1883"
EOL

echo "✅ 机器人ID已设置为: $ROBOT_ID"
echo "📄 配置文件: $CONFIG_FILE"

EOF

# 运行脚本
chmod +x /tmp/set_robot_id.sh
/tmp/set_robot_id.sh
```

---

## 🔍 验证配置

### 方法1: 查看配置文件

```bash
# Linux
cat /home/wheeltec/wheeltec_ros2/src/turn_on_wheeltec_robot/config/robot_id.yaml

# Windows
type src\turn_on_wheeltec_robot\config\robot_id.yaml
```

### 方法2: 启动节点并查看日志

```bash
# 启动节点
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py

# 查看日志，应该显示:
# [INFO] [ws_nav_bridge_node]: 从配置文件加载机器人ID: 1_robot_8
# [INFO] [ws_nav_bridge_node]: 机器人ID: 1_robot_8
# [INFO] [ws_nav_bridge_node]: WebSocket URL: ws://websocket.lovelyrobot.cn:8874/websocket/1_robot_8
```

---

## 📝 机器人ID格式说明

### 标准格式

```
用户ID_robot_编号
```

### 示例

| 机器人ID | 说明 |
|----------|------|
| `1_robot_8` | 用户1的8号机器人 |
| `1_robot_9` | 用户1的9号机器人 |
| `2_robot_1` | 用户2的1号机器人 |
| `2_robot_5` | 用户2的5号机器人 |
| `admin_robot_test` | 管理员的测试机器人 |

### 命名规则

- ✅ 使用下划线分隔
- ✅ 可以包含数字和字母
- ✅ 区分大小写
- ❌ 不要使用空格
- ❌ 不要使用特殊字符（除了下划线）

---

## 🔄 修改后重启节点

修改配置文件后，需要重启节点才能生效：

```bash
# 1. 停止当前运行的节点（Ctrl + C）

# 2. 重新启动节点
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py
```

**或者使用参数覆盖（临时修改）：**

```bash
# 不修改配置文件，直接用参数指定
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py robot_id:=1_robot_9
```

---

## 🚀 快速配置脚本

### 一键设置脚本（Linux）

```bash
# 保存为 set_robot_id.sh
#!/bin/bash

ROBOT_ID=$1

if [ -z "$ROBOT_ID" ]; then
    echo "用法: $0 <机器人ID>"
    echo "示例: $0 1_robot_8"
    exit 1
fi

CONFIG_FILE="/home/wheeltec/wheeltec_ros2/src/turn_on_wheeltec_robot/config/robot_id.yaml"

# 创建目录（如果不存在）
mkdir -p $(dirname "$CONFIG_FILE")

# 写入配置
cat > "$CONFIG_FILE" << EOF
robot_config:
  robot_id: "$ROBOT_ID"
  robot_name: "Wheeltec Robot"
  robot_type: "wheeltec"
  websocket_server: "ws://websocket.lovelyrobot.cn:8874"
  mqtt_server: "tcp://mqtt.lovelyrobot.cn:1883"
EOF

echo "✅ 机器人ID已设置为: $ROBOT_ID"
cat "$CONFIG_FILE"
```

**使用方法：**

```bash
chmod +x set_robot_id.sh
./set_robot_id.sh 1_robot_8
```

---

## 📋 多机器人管理

如果你有多个机器人，可以为每个机器人创建不同的配置文件：

```bash
# 机器人1
robot_id.yaml          → robot_id: "1_robot_1"

# 机器人2
robot_id_2.yaml        → robot_id: "1_robot_2"

# 机器人3
robot_id_3.yaml        → robot_id: "1_robot_3"
```

**启动时指定配置文件：**

```bash
# 机器人1
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py \
  robot_id_config_file:=/path/to/robot_id.yaml

# 机器人2
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py \
  robot_id_config_file:=/path/to/robot_id_2.yaml
```

---

## 💡 常见问题

### Q1: 修改配置文件后不生效？

**解决:** 重启节点

```bash
# 停止节点（Ctrl + C）
# 重新启动
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py
```

### Q2: 配置文件不存在？

**解决:** 手动创建

```bash
# 创建目录
mkdir -p /home/wheeltec/wheeltec_ros2/src/turn_on_wheeltec_robot/config

# 创建配置文件
nano /home/wheeltec/wheeltec_ros2/src/turn_on_wheeltec_robot/config/robot_id.yaml
```

### Q3: 想临时测试不同的ID？

**解决:** 使用启动参数

```bash
# 不修改配置文件，直接指定
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py robot_id:=test_robot_1
```

### Q4: 多个节点能共享一个配置文件吗？

**答:** 可以！所有需要机器人ID的节点都可以读取同一个配置文件。

---

**配置完成！** 🎉

现在你的机器人会使用新的ID连接到WebSocket服务器。

