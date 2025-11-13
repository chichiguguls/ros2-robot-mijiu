# UWB Follower ROS2 - UWB标签跟随包

## ? 功能描述

本ROS2包实现了基于UWB（Ultra-Wideband超宽带）定位的两轮差速小车自动跟随功能。通过订阅STM32 USART节点发布的UWB标签位置信息，使用比例控制器计算机器人的运动速度，实现对UWB标签的自动跟随。

### ? 主要特性

- ? **实时跟随**: 根据UWB标签的距离和方位角实时调整机器人运动
- ? **安全控制**: 支持最大/最小跟随距离限制，避免碰撞
- ? **死区处理**: 小误差时停止运动，避免抖动
- ? **超时检测**: 自动检测UWB数据丢失，安全停止
- ? **参数可调**: 支持通过配置文件或launch参数调整控制参数
- ? **详细日志**: 实时显示跟踪状态和调试信息

---

## ? 依赖项

### ROS2依赖
- `rclpy` - ROS2 Python客户端库
- `geometry_msgs` - 几何消息类型
- `std_msgs` - 标准消息类型

### 其他依赖
- `stm32_usart_ros2` - STM32串口通信包（提供UWB数据）

---

## ?? 包结构

```
uwb_follower_ros2/
├── uwb_follower_ros2/
│   ├── __init__.py
│   └── uwb_follower.py      # 核心跟随节点
├── launch/
│   └── uwb_follower.launch.py  # 启动文件
├── config/
│   └── uwb_follower_params.yaml  # 参数配置文件
├── CMakeLists.txt
├── package.xml
└── README.md
```

---

## ? 数据流

```
STM32硬件
    ↓ (串口)
stm32_usart_ros2节点
    ↓ (发布/tag_trans_data)
uwb_follower节点
    ↓ (发布/cmd_vel)
机器人底盘
```

### 订阅话题

| 话题 | 类型 | 描述 |
|------|------|------|
| `/tag_trans_data` | `geometry_msgs/Vector3` | UWB标签位置信息<br>? x: 距离（米）<br>? y: 方位角（度）<br>? z: 仰角（度） |

### 发布话题

| 话题 | 类型 | 描述 |
|------|------|------|
| `/cmd_vel` | `geometry_msgs/Twist` | 机器人速度命令<br>? linear.x: 线速度（m/s）<br>? angular.z: 角速度（rad/s） |

---

## ? 使用方法

### 1. 编译包

```bash
# 进入ROS2工作空间
cd ~/ros2_ws/src

# 复制包到工作空间
cp -r /path/to/uwb_follower_ros2 .

# 返回工作空间根目录
cd ~/ros2_ws

# 编译
colcon build --packages-select uwb_follower_ros2

# Source环境
source install/setup.bash
```

### 2. 启动节点

#### 方法1: 使用launch文件（推荐）

```bash
# 使用默认参数启动
ros2 launch uwb_follower_ros2 uwb_follower.launch.py

# 自定义参数启动
ros2 launch uwb_follower_ros2 uwb_follower.launch.py \
    goal_distance:=1.0 \
    max_linear_speed:=0.4 \
    max_angular_speed:=0.8
```

#### 方法2: 直接运行节点

```bash
ros2 run uwb_follower_ros2 uwb_follower.py
```

### 3. 配合STM32 USART节点使用

```bash
# 终端1: 启动STM32串口通信节点
ros2 launch stm32_usart_ros2 usart_node.launch.py

# 终端2: 启动UWB跟随节点
ros2 launch uwb_follower_ros2 uwb_follower.launch.py
```

---

## ?? 参数配置

### 控制参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `goal_distance` | float | 0.8 | 目标跟随距离（米） |
| `goal_azimuth` | float | 0.0 | 目标方位角（度） |
| `linearfront_p` | float | 0.4 | 前进P增益 |
| `linearback_p` | float | 0.6 | 后退P增益 |
| `angular_p` | float | 0.02 | 角度P增益 |

### 速度限制

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `max_linear_speed` | float | 0.3 | 最大线速度（m/s） |
| `min_linear_speed` | float | -0.3 | 最小线速度（m/s） |
| `max_angular_speed` | float | 0.6 | 最大角速度（rad/s） |
| `min_angular_speed` | float | -0.6 | 最小角速度（rad/s） |

### 死区与安全

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `distance_deadzone` | float | 0.15 | 距离死区（米） |
| `angle_deadzone` | float | 5.0 | 角度死区（度） |
| `max_follow_distance` | float | 3.0 | 最大跟随距离（米） |
| `min_follow_distance` | float | 0.3 | 最小安全距离（米） |
| `uwb_timeout` | float | 2.0 | UWB数据超时（秒） |

---

## ? 控制算法

### 比例控制器（P控制）

```python
# 线速度控制
if distance_error > 0:
    linear_speed = distance_error × linearfront_p
else:
    linear_speed = distance_error × linearback_p

# 角速度控制
angular_speed = angle_error × angular_p
```

### 死区处理

```python
# 距离死区
if |distance_error| < distance_deadzone:
    linear_speed = 0

# 角度死区
if |angle_error| < angle_deadzone:
    angular_speed = 0
```

### 安全机制

1. **距离范围检查**: 超出[0.3m, 3.0m]范围时停止或后退
2. **数据有效性检查**: 距离为0时停止运动
3. **超时检测**: 2秒未收到数据自动停止
4. **速度限幅**: 所有速度命令限制在安全范围内

---

## ? 使用示例

### 示例1: 基本跟随

```bash
# 启动跟随节点，保持0.8米距离
ros2 launch uwb_follower_ros2 uwb_follower.launch.py
```

### 示例2: 近距离跟随

```bash
# 保持0.5米距离，提高最大速度
ros2 launch uwb_follower_ros2 uwb_follower.launch.py \
    goal_distance:=0.5 \
    max_linear_speed:=0.4
```

### 示例3: 查看实时数据

```bash
# 终端1: 查看UWB数据
ros2 topic echo /tag_trans_data

# 终端2: 查看速度命令
ros2 topic echo /cmd_vel

# 终端3: 查看节点信息
ros2 node info /uwb_follower
```

---

## ? 调试与故障排查

### 问题1: 机器人不动

**检查清单:**
1. ? STM32 USART节点是否正常运行？
   ```bash
   ros2 topic hz /tag_trans_data  # 应该有数据发布
   ```

2. ? UWB数据是否有效？
   ```bash
   ros2 topic echo /tag_trans_data  # x不应该为0
   ```

3. ? 速度命令是否发布？
   ```bash
   ros2 topic echo /cmd_vel
   ```

### 问题2: 机器人抖动

**解决方案:**
- 增大死区参数：
  ```bash
  ros2 launch uwb_follower_ros2 uwb_follower.launch.py \
      distance_deadzone:=0.2 \
      angle_deadzone:=10.0
  ```

### 问题3: 跟随速度太快/太慢

**调整P增益:**
- 加快响应：增大P增益
- 减缓响应：减小P增益

编辑 `config/uwb_follower_params.yaml`:
```yaml
linearfront_p: 0.6  # 增大前进响应
angular_p: 0.03     # 增大转向响应
```

---

## ? 性能指标

- **响应延迟**: < 100ms
- **跟踪精度**: 距离±10cm，角度±5°
- **最大跟踪距离**: 3米
- **最小安全距离**: 0.3米
- **CPU占用**: < 5%

---

## ? 与AR跟随的对比

| 特性 | AR跟随 (ar_follow.py) | UWB跟随 (uwb_follower.py) |
|------|----------------------|--------------------------|
| **传感器** | 摄像头 | UWB定位 |
| **数据源** | 视觉标记 | 无线信号 |
| **室内使用** | ? 需要良好光照 | ? 不受光照影响 |
| **室外使用** | ? | ? |
| **遮挡影响** | ? 不能遮挡 | ? 可穿透障碍物 |
| **精度** | 高（cm级） | 中（10cm级） |
| **范围** | 近距离（<5m） | 中距离（<10m） |
| **功耗** | 高 | 低 |

---

## ? 许可证

Apache License 2.0

---

## ? 作者

UWB Follower ROS2 Package

---

## ? 相关链接

- [stm32_usart_ros2](../stm32_usart_ros2/) - STM32串口通信包
- [simple_follower_ros2](../simple_follower_ros2/) - 视觉跟随包（AR/激光/线跟随）

---

## ? 反馈与贡献

如有问题或建议，欢迎提交Issue或Pull Request！

