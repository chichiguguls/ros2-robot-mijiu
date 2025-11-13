# UWB Follower 使用指南

## 快速开始

### 1. 准备工作

确保已安装并启动：
- ? ROS2 (Humble或Foxy)
- ? STM32 USART节点（提供UWB数据）
- ? 机器人底盘驱动节点

### 2. 一键启动

```bash
cd ~/ros2_ws/src/uwb_follower_ros2
chmod +x quick_start.sh
./quick_start.sh
```

### 3. 手动启动

```bash
# 进入工作空间
cd ~/ros2_ws

# 编译
colcon build --packages-select uwb_follower_ros2

# Source环境
source install/setup.bash

# 启动
ros2 launch uwb_follower_ros2 uwb_follower.launch.py
```

---

## 完整系统启动流程

### 终端1: 启动STM32串口节点

```bash
# Source环境
source ~/ros2_ws/install/setup.bash

# 启动串口通信节点（接收UWB数据）
ros2 launch stm32_usart_ros2 usart_node.launch.py
```

**预期输出:**
```
[INFO] [usart_node]: Serial port initialized successfully: /dev/ttyACM0 @ 115200
[INFO] [usart_node]: USART node started successfully, waiting for data...
[INFO] [usart_node]: Received data - Distance: 0.85m, Azimuth: 12.5deg, Elevation: 5.2deg
```

### 终端2: 启动UWB跟随节点

```bash
# Source环境
source ~/ros2_ws/install/setup.bash

# 启动跟随节点
ros2 launch uwb_follower_ros2 uwb_follower.launch.py
```

**预期输出:**
```
==================================================
  UWB Follower - UWB标签跟随节点
==================================================
[INFO] [uwb_follower]: UWB Follower节点已启动
[INFO] [uwb_follower]: 目标距离: 0.8米, 目标方位角: 0.0度
[INFO] [uwb_follower]: 跟踪中 - 距离: 0.85m (误差: +0.05m), 方位角: 12.5° (误差: +12.5°)
```

### 终端3: 监控机器人运动（可选）

```bash
# 查看速度命令
ros2 topic echo /cmd_vel

# 查看UWB数据
ros2 topic echo /tag_trans_data

# 查看节点信息
ros2 node info /uwb_follower
```

---

## 参数调整

### 方法1: 修改配置文件

编辑 `config/uwb_follower_params.yaml`:

```yaml
uwb_follower:
  ros__parameters:
    goal_distance: 1.0        # 改为保持1米距离
    max_linear_speed: 0.4     # 提高最大速度
    distance_deadzone: 0.2    # 增大死区，减少抖动
```

然后重启节点。

### 方法2: Launch参数

```bash
ros2 launch uwb_follower_ros2 uwb_follower.launch.py \
    goal_distance:=1.0 \
    max_linear_speed:=0.4 \
    max_angular_speed:=0.8
```

---

## 常见场景

### 场景1: 室内人员跟随

**需求:** 机器人跟随佩戴UWB标签的人员

**配置:**
```bash
ros2 launch uwb_follower_ros2 uwb_follower.launch.py \
    goal_distance:=1.2 \
    max_linear_speed:=0.35
```

### 场景2: 物体搬运跟随

**需求:** 机器人跟随贴有UWB标签的推车

**配置:**
```bash
ros2 launch uwb_follower_ros2 uwb_follower.launch.py \
    goal_distance:=0.5 \
    max_linear_speed:=0.25 \
    distance_deadzone:=0.1
```

### 场景3: 近距离精确跟随

**需求:** 保持较近距离，精确对齐

**配置:**
```bash
ros2 launch uwb_follower_ros2 uwb_follower.launch.py \
    goal_distance:=0.4 \
    angle_deadzone:=3.0 \
    linearfront_p:=0.5
```

---

## 故障排查

### 问题1: 提示"UWB数据无效"

**原因:** 未收到有效的UWB数据

**解决:**
1. 检查STM32节点是否运行:
   ```bash
   ros2 node list | grep usart
   ```

2. 检查话题是否发布:
   ```bash
   ros2 topic hz /tag_trans_data
   ```

3. 查看数据内容:
   ```bash
   ros2 topic echo /tag_trans_data
   ```
   确保x（距离）不为0

### 问题2: 机器人不跟随

**原因:** 距离超出范围或角度误差过大

**解决:**
1. 查看实时日志，确认是否收到数据
2. 检查当前距离是否在0.3-3.0米范围内
3. 调整参数:
   ```bash
   # 扩大跟随范围
   ros2 launch uwb_follower_ros2 uwb_follower.launch.py \
       max_follow_distance:=5.0
   ```

### 问题3: 机器人抖动严重

**原因:** P增益过大或死区过小

**解决:**
```bash
# 降低增益，增大死区
ros2 launch uwb_follower_ros2 uwb_follower.launch.py \
    linearfront_p:=0.3 \
    angular_p:=0.015 \
    distance_deadzone:=0.2 \
    angle_deadzone:=8.0
```

### 问题4: 响应速度太慢

**原因:** P增益过小

**解决:**
```bash
# 提高增益
ros2 launch uwb_follower_ros2 uwb_follower.launch.py \
    linearfront_p:=0.6 \
    angular_p:=0.03
```

---

## 性能优化

### 1. 减少CPU占用

- 降低日志输出频率（修改代码中的 `callback_count % 10`）
- 使用更高效的消息类型

### 2. 提高响应速度

- 增大P增益
- 减小死区范围
- 检查UWB数据发布频率

### 3. 提高稳定性

- 增大死区范围
- 降低最大速度
- 增加数据滤波

---

## 安全注意事项

?? **重要提示:**

1. **首次测试:** 在开阔空间进行，远离障碍物
2. **速度设置:** 从低速开始测试，逐步提高
3. **急停准备:** 随时准备按Ctrl+C或急停按钮
4. **距离范围:** 确保UWB标签在有效范围内
5. **环境检查:** 避免在复杂环境中使用（可能影响UWB信号）

---

## 调试技巧

### 1. 实时监控所有数据

```bash
# 安装rqt工具
sudo apt install ros-humble-rqt*

# 启动rqt
rqt
```

选择 Plugins → Topics → Topic Monitor，查看所有话题数据。

### 2. 录制数据包

```bash
# 录制
ros2 bag record -a

# 回放
ros2 bag play <bag文件>
```

### 3. 查看TF树

```bash
# 安装tf2工具
sudo apt install ros-humble-tf2-tools

# 查看TF树
ros2 run tf2_tools view_frames.py
```

---

## 扩展功能

### 1. 添加障碍物避障

结合激光雷达数据，添加避障逻辑。

### 2. 多目标跟随

支持多个UWB标签，选择最近的目标跟随。

### 3. 路径规划

集成导航堆栈，实现更智能的跟随。

---

## 相关命令参考

```bash
# 查看所有ROS2节点
ros2 node list

# 查看所有话题
ros2 topic list

# 查看话题类型
ros2 topic type /tag_trans_data

# 查看消息定义
ros2 interface show geometry_msgs/msg/Vector3

# 测试发布数据（模拟UWB）
ros2 topic pub /tag_trans_data geometry_msgs/msg/Vector3 "{x: 1.0, y: 0.0, z: 0.0}"

# 停止节点
ros2 lifecycle set /uwb_follower shutdown
```

---

## 更多帮助

- ? 查看 [README.md](README.md) 了解详细说明
- ? 遇到问题？检查日志输出
- ? 需要定制？修改源代码并重新编译

祝使用愉快！?

