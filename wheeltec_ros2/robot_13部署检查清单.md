# robot_13 WebSocket跟随控制 - 部署检查清单 ✅

> 使用本清单确保系统正确部署和运行

---

## 📋 部署前检查

### 1. 环境准备 ☑️

```bash
# 检查ROS2环境
[ ] ROS2已安装（Humble/Foxy）
[ ] 工作空间路径: ~/wheeltec_ros2
[ ] 环境文件存在: ~/wheeltec_ros2/install/setup.bash
```

**验证命令**:
```bash
ls -l ~/wheeltec_ros2/install/setup.bash
```

---

### 2. 依赖检查 ☑️

```bash
# Python依赖
[ ] websockets库已安装
[ ] rclpy库已安装
[ ] yaml库已安装
```

**验证命令**:
```bash
python3 -c "import websockets; import rclpy; import yaml; print('✅ 所有依赖已安装')"
```

**安装命令（如缺失）**:
```bash
pip3 install websockets
```

---

### 3. 依赖功能包检查 ☑️

```bash
# UWB跟随相关
[ ] uwb_follower_ros2 包已编译
[ ] stm32_usart_ros2 包已编译
[ ] 跟随脚本存在: ~/wheeltec_ros2/start_uwb_and_usart.sh
[ ] 跟随脚本可执行
```

**验证命令**:
```bash
ros2 pkg list | grep uwb_follower
ros2 pkg list | grep stm32_usart
ls -l ~/wheeltec_ros2/start_uwb_and_usart.sh
```

**修复命令（如缺失）**:
```bash
chmod +x ~/wheeltec_ros2/start_uwb_and_usart.sh
```

---

## 🔨 编译部署

### 4. 编译ws_nav_bridge包 ☑️

```bash
[ ] 进入工作空间
[ ] 执行colcon build
[ ] 编译成功无错误
[ ] 加载环境
```

**执行命令**:
```bash
cd ~/wheeltec_ros2
colcon build --packages-select ws_nav_bridge
source install/setup.bash
```

**预期输出**:
```
Starting >>> ws_nav_bridge
Finished <<< ws_nav_bridge [XXs]
Summary: 1 package finished
```

---

### 5. 验证安装 ☑️

```bash
[ ] 功能包可识别
[ ] 节点可执行文件存在
[ ] Launch文件可访问
[ ] 配置文件存在
```

**验证命令**:
```bash
# 检查功能包
ros2 pkg list | grep ws_nav_bridge

# 检查可执行文件
ros2 pkg executables ws_nav_bridge

# 预期输出包含:
# ws_nav_bridge ws_follow_control_node
# ws_nav_bridge ws_nav_bridge_node
```

---

## 🧪 功能测试

### 6. 运行自动化测试 ☑️

```bash
[ ] 执行测试脚本
[ ] 所有测试项通过
```

**执行命令**:
```bash
cd ~/wheeltec_ros2
chmod +x test_follow_control.sh
./test_follow_control.sh
```

**预期输出**:
```
✓ ROS2环境文件
✓ 跟随脚本存在
✓ ws_nav_bridge包
...
✅ 所有测试通过！系统已就绪。
```

---

### 7. 手动功能测试 ☑️

#### 7.1 节点启动测试
```bash
[ ] 节点可以启动
[ ] 无错误日志
[ ] WebSocket尝试连接
```

**执行命令**:
```bash
# 启动节点（Ctrl+C停止）
cd ~/wheeltec_ros2
source install/setup.bash
ros2 run ws_nav_bridge ws_follow_control_node
```

**预期输出**:
```
[INFO] [ws_follow_control]: 🤖 跟随控制机器人ID: robot_13
[INFO] [ws_follow_control]: 🔗 WebSocket URL: ws://...
[INFO] [ws_follow_control]: 🔄 正在连接到 ws://...
[INFO] [ws_follow_control]: ✅ WebSocket连接成功！
```

---

#### 7.2 跟随脚本测试
```bash
[ ] 脚本可以启动
[ ] UWB节点成功启动
[ ] 脚本可以停止
[ ] 节点成功清理
```

**执行命令**:
```bash
# 测试启动
./start_uwb_and_usart.sh

# 等待2秒，检查节点
sleep 2
ros2 node list | grep uwb

# 应该看到:
# /uwb_follower
# /stm32_usart_node

# 测试停止
./start_uwb_and_usart.sh stop

# 验证节点已停止
ros2 node list | grep uwb  # 应该无输出
```

---

#### 7.3 脚本启动测试
```bash
[ ] 启动脚本存在
[ ] 启动脚本可执行
[ ] 节点通过脚本正常启动
```

**执行命令**:
```bash
chmod +x start_follow_control.sh
./start_follow_control.sh
```

---

## 🌐 网络连接测试

### 8. WebSocket连接测试 ☑️

```bash
[ ] 服务器地址可访问
[ ] robot_13频道可连接
[ ] 消息可以接收
```

**验证方法**:
1. 启动节点
2. 查看日志，确认连接成功
3. 发送测试消息（通过WebSocket客户端）

**预期日志**:
```
[INFO] ✅ WebSocket连接成功！
[INFO] 📨 收到消息: {...}
```

---

## 🎮 完整系统测试

### 9. 端到端测试 ☑️

#### 测试场景1: 启动跟随模式

```bash
步骤:
[ ] 1. 启动底盘节点
[ ] 2. 启动robot_13节点
[ ] 3. 发送flagType="1"消息
[ ] 4. 验证跟随节点启动
[ ] 5. 验证/cmd_vel有数据
```

**执行**:
```bash
# 终端1: 底盘
ros2 launch turn_on_wheeltec_robot turn_on_wheeltec_robot.launch.py

# 终端2: robot_13
./start_follow_control.sh

# 终端3: 监控
ros2 topic echo /cmd_vel

# 然后通过WebSocket发送:
# {"message_location": "robot_13", "flagType": "1"}

# 终端4: 验证UWB节点
ros2 node list | grep uwb
```

**预期结果**:
- ✅ 节点日志显示 "✅ 跟随脚本启动成功"
- ✅ UWB节点出现
- ✅ /cmd_vel有速度数据

---

#### 测试场景2: 切换到遥控模式

```bash
步骤:
[ ] 1. 在跟随模式运行时
[ ] 2. 发送flagType="0"消息
[ ] 3. 验证跟随节点停止
[ ] 4. 验证机器人停止
```

**执行**:
```bash
# 通过WebSocket发送:
# {"message_location": "robot_13", "flagType": "0"}

# 验证UWB节点已停止
ros2 node list | grep uwb  # 应无输出
```

**预期结果**:
- ✅ 节点日志显示 "✅ 跟随模式已停止"
- ✅ UWB节点消失
- ✅ 机器人停止移动

---

## 🔧 配置检查

### 10. 配置文件检查 ☑️

```bash
[ ] 配置文件存在
[ ] robot_id正确 (robot_13)
[ ] websocket_server地址正确
[ ] follow_script_path路径正确
[ ] 参数格式正确
```

**验证命令**:
```bash
cat src/ws_nav_bridge/config/ws_follow_control_params.yaml
```

**关键参数检查**:
- ✅ `robot_id: 'robot_13'`
- ✅ `websocket_server: 'ws://websocket.lovelyrobot.cn:8874'`
- ✅ `follow_script_path: '/home/wheeltec/wheeltec_ros2/start_uwb_and_usart.sh'`

---

## 📝 文档检查

### 11. 文档完整性 ☑️

```bash
[ ] README_WebSocket跟随控制.md 存在
[ ] robot_13快速参考.md 存在
[ ] WebSocket跟随控制使用指南.md 存在
[ ] WebSocket跟随控制实施总结.md 存在
[ ] WebSocket跟随控制文件清单.md 存在
```

**验证命令**:
```bash
ls -l README_WebSocket跟随控制.md
ls -l src/ws_nav_bridge/robot_13快速参考.md
ls -l src/ws_nav_bridge/WebSocket跟随控制使用指南.md
ls -l WebSocket跟随控制实施总结.md
ls -l WebSocket跟随控制文件清单.md
```

---

## 🚨 故障排查

### 12. 常见问题检查 ☑️

#### 问题1: 编译失败
```bash
[ ] 检查setup.py是否包含ws_follow_control_node入口点
[ ] 检查Python文件语法
[ ] 重新source环境
```

**修复**:
```bash
cd ~/wheeltec_ros2
rm -rf build/ install/ log/
colcon build --packages-select ws_nav_bridge
source install/setup.bash
```

---

#### 问题2: WebSocket连接失败
```bash
[ ] 检查网络连接
[ ] ping服务器
[ ] 检查防火墙
```

**修复**:
```bash
# 测试网络
ping websocket.lovelyrobot.cn

# 检查端口
telnet websocket.lovelyrobot.cn 8874
```

---

#### 问题3: 跟随脚本启动失败
```bash
[ ] 检查脚本权限
[ ] 检查脚本路径
[ ] 检查UWB节点编译
```

**修复**:
```bash
chmod +x ~/wheeltec_ros2/start_uwb_and_usart.sh

# 手动测试脚本
./start_uwb_and_usart.sh
```

---

## ✅ 最终检查清单

### 核心功能 ✅

- [ ] ✅ 节点可以启动
- [ ] ✅ WebSocket可以连接
- [ ] ✅ flagType="1"启动跟随
- [ ] ✅ flagType="0"停止跟随
- [ ] ✅ 进程自动管理
- [ ] ✅ 状态反馈正常

### 稳定性 ✅

- [ ] ✅ 断线自动重连
- [ ] ✅ 异常自动清理
- [ ] ✅ 节点关闭时清理进程
- [ ] ✅ 无内存泄漏
- [ ] ✅ 日志输出正常

### 文档 ✅

- [ ] ✅ 使用文档完整
- [ ] ✅ 快速参考可用
- [ ] ✅ 测试脚本可执行
- [ ] ✅ 故障排查指南清晰

---

## 🎉 部署完成

### 签署确认

```
部署人员: _______________
部署日期: _______________
测试结果: [ ] 通过  [ ] 失败
备注: _____________________
```

---

## 📞 快速命令参考

### 日常使用

```bash
# 启动
./start_follow_control.sh

# 停止
./start_follow_control.sh stop

# 测试
./test_follow_control.sh

# 查看日志
ros2 node info /ws_follow_control

# 紧急停止
pkill -f ws_follow_control_node
./start_uwb_and_usart.sh stop
```

---

## 📚 相关文档

- **快速开始**: `README_WebSocket跟随控制.md`
- **快速参考**: `src/ws_nav_bridge/robot_13快速参考.md`
- **完整文档**: `src/ws_nav_bridge/WebSocket跟随控制使用指南.md`
- **实施总结**: `WebSocket跟随控制实施总结.md`

---

<div align="center">

**✅ 部署检查清单完成！**

**系统已就绪，开始使用！** 🚀

</div>



