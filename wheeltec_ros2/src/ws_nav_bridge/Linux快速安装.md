# WebSocket导航桥接节点 - Linux快速安装

## 🚀 完整安装步骤（复制粘贴即可）

### 步骤1: 安装Python依赖

```bash
# 安装websockets库
pip3 install websockets

# 验证安装
python3 -c "import websockets; print('✅ websockets安装成功，版本:', websockets.__version__)"
```

**如果安装慢，使用国内镜像：**
```bash
pip3 install websockets -i https://pypi.tuna.tsinghua.edu.cn/simple
```

**如果提示权限问题：**
```bash
pip3 install --user websockets
```

---

### 步骤2: 编译包

```bash
# 进入工作空间
cd /home/wheeltec/wheeltec_ros2

# 编译ws_nav_bridge包
colcon build --packages-select ws_nav_bridge

# 加载环境
source install/setup.bash
```

**预期输出：**
```
Starting >>> ws_nav_bridge
Finished <<< ws_nav_bridge [0.5s]

Summary: 1 package finished [0.7s]
```

---

### 步骤3: 验证安装

```bash
# 检查包是否存在
ros2 pkg list | grep ws_nav_bridge

# 预期输出: ws_nav_bridge

# 查看包路径
ros2 pkg prefix ws_nav_bridge

# 预期输出: /home/wheeltec/wheeltec_ros2/install/ws_nav_bridge

# 查看可执行文件
ros2 pkg executables ws_nav_bridge

# 预期输出: ws_nav_bridge ws_nav_bridge_node
```

---

### 步骤4: 修改配置

```bash
# 编辑配置文件
nano src/ws_nav_bridge/config/ws_nav_bridge_params.yaml
```

**修改机器人ID：**
```yaml
ws_nav_bridge_node:
  ros__parameters:
    robot_id: "robot_001"  # 改成你的机器人ID
    websocket_server: "ws://websocket.lovelyrobot.cn:8874"
    reconnect_interval: 5.0
    frame_id: "map"
```

**保存并退出：**
- 按 `Ctrl + O` 保存
- 按 `Enter` 确认
- 按 `Ctrl + X` 退出

---

### 步骤5: 启动节点

```bash
# 方法1: 使用launch文件（推荐）
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py robot_id:=robot_001

# 方法2: 直接运行节点
ros2 run ws_nav_bridge ws_nav_bridge_node --ros-args -p robot_id:=robot_001
```

**成功启动的标志：**
```
[INFO] [ws_nav_bridge_node]: 机器人ID: robot_001
[INFO] [ws_nav_bridge_node]: WebSocket URL: ws://websocket.lovelyrobot.cn:8874/websocket/robot_001
[INFO] [ws_nav_bridge_node]: WebSocket导航桥接节点已启动
[INFO] [ws_nav_bridge_node]: 正在连接到 ws://websocket.lovelyrobot.cn:8874/websocket/robot_001...
[INFO] [ws_nav_bridge_node]: ✅ WebSocket连接成功！
```

---

## 🐛 常见问题解决

### 问题1: Package 'ws_nav_bridge' not found

**原因：** 包还没有编译

**解决：**
```bash
cd /home/wheeltec/wheeltec_ros2
colcon build --packages-select ws_nav_bridge
source install/setup.bash
```

### 问题2: ModuleNotFoundError: No module named 'websockets'

**原因：** Python依赖未安装

**解决：**
```bash
pip3 install websockets
# 或使用国内镜像
pip3 install websockets -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 问题3: 编译失败

**解决：**
```bash
# 清理后重新编译
cd /home/wheeltec/wheeltec_ros2
rm -rf build/ws_nav_bridge install/ws_nav_bridge log/ws_nav_bridge
colcon build --packages-select ws_nav_bridge --symlink-install
source install/setup.bash
```

### 问题4: 每次重启终端都提示找不到包

**原因：** 没有加载ROS2环境

**解决：**
```bash
# 每次打开新终端都要执行
cd /home/wheeltec/wheeltec_ros2
source install/setup.bash
```

**永久解决（添加到bashrc）：**
```bash
echo "source /home/wheeltec/wheeltec_ros2/install/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

### 问题5: WebSocket连接失败

**检查网络：**
```bash
# 检查能否ping通服务器
ping websocket.lovelyrobot.cn

# 检查端口
telnet websocket.lovelyrobot.cn 8874
# 或使用nc
nc -zv websocket.lovelyrobot.cn 8874
```

---

## ✅ 一键安装脚本

创建一个安装脚本，一次性完成所有步骤：

```bash
# 创建安装脚本
cat > /tmp/install_ws_nav_bridge.sh << 'EOF'
#!/bin/bash

echo "=========================================="
echo "WebSocket导航桥接节点 - 一键安装"
echo "=========================================="

# 1. 安装Python依赖
echo ""
echo "步骤1: 安装Python依赖..."
pip3 install websockets -i https://pypi.tuna.tsinghua.edu.cn/simple

# 验证
python3 -c "import websockets; print('✅ websockets安装成功')" || {
    echo "❌ websockets安装失败"
    exit 1
}

# 2. 进入工作空间
cd /home/wheeltec/wheeltec_ros2

# 3. 编译包
echo ""
echo "步骤2: 编译ws_nav_bridge包..."
colcon build --packages-select ws_nav_bridge

if [ $? -eq 0 ]; then
    echo "✅ 编译成功"
else
    echo "❌ 编译失败"
    exit 1
fi

# 4. 加载环境
source install/setup.bash

# 5. 验证
echo ""
echo "步骤3: 验证安装..."
ros2 pkg list | grep ws_nav_bridge > /dev/null
if [ $? -eq 0 ]; then
    echo "✅ ws_nav_bridge包已成功安装"
else
    echo "❌ 找不到ws_nav_bridge包"
    exit 1
fi

echo ""
echo "=========================================="
echo "✅ 安装完成！"
echo "=========================================="
echo ""
echo "下一步："
echo "1. 修改配置文件: nano src/ws_nav_bridge/config/ws_nav_bridge_params.yaml"
echo "2. 启动节点: ros2 launch ws_nav_bridge ws_nav_bridge.launch.py robot_id:=robot_001"
echo ""

EOF

# 运行安装脚本
chmod +x /tmp/install_ws_nav_bridge.sh
/tmp/install_ws_nav_bridge.sh
```

---

## 📋 安装检查清单

- [ ] Python依赖已安装：`pip3 install websockets`
- [ ] 包已编译：`colcon build --packages-select ws_nav_bridge`
- [ ] 环境已加载：`source install/setup.bash`
- [ ] 包可以找到：`ros2 pkg list | grep ws_nav_bridge`
- [ ] 配置已修改：修改 `robot_id`
- [ ] 节点可以启动：`ros2 launch ws_nav_bridge ws_nav_bridge.launch.py`

---

## 🧪 测试安装

### 1. 使用Python测试客户端

```bash
cd /home/wheeltec/wheeltec_ros2/src/ws_nav_bridge/examples
python3 test_websocket_client.py
```

### 2. 查看节点状态

```bash
# 启动节点后，在新终端执行
ros2 node list
ros2 node info /ws_nav_bridge_node
```

---

## 📝 完整命令汇总

```bash
# 完整安装流程（复制粘贴）
cd /home/wheeltec/wheeltec_ros2
pip3 install websockets -i https://pypi.tuna.tsinghua.edu.cn/simple
colcon build --packages-select ws_nav_bridge
source install/setup.bash
ros2 pkg list | grep ws_nav_bridge

# 修改配置
nano src/ws_nav_bridge/config/ws_nav_bridge_params.yaml
# 修改 robot_id: "robot_001"

# 启动节点
ros2 launch ws_nav_bridge ws_nav_bridge.launch.py robot_id:=robot_001
```

---

## 💡 提示

1. **每次打开新终端都要执行：** `source install/setup.bash`
2. **建议添加到bashrc：** 这样就不用每次手动执行了
   ```bash
   echo "source /home/wheeltec/wheeltec_ros2/install/setup.bash" >> ~/.bashrc
   ```
3. **使用国内镜像：** 安装Python包时使用 `-i https://pypi.tuna.tsinghua.edu.cn/simple`

---

**安装完成！** 🎉

如有问题，请查看 [手动安装指南.md](手动安装指南.md) 获取更详细的说明。

