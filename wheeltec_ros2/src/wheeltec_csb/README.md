# Wheeltec CSB 超声波避障系统

基于DYP-A21超声波雷达 + E08四合一转接模组的ROS2避障系统

## 🔧 硬件配置

- **超声波雷达**: 3个 DYP-A21 (UART受控输出模式)
- **转接模组**: 1个 E08四合一转接模组 (UART自动输出)
- **连接方式**: E08实现一拖三，自动输出模式
- **通信参数**: 
  - 波特率: 9600bps
  - 数据位: 8
  - 停止位: 1
  - 校验: 无

## 📍 传感器布局

```
        [前方]
         ↑
    ┌────────────┐
    │            │  [中部]
    │   机器人   │  →
    │            │
    └────────────┘
         ↓
        [后方]
```

- **前方传感器**: 底部，朝前，用于前进避障
- **中部传感器**: 中部，朝前，辅助前进避障
- **后方传感器**: 底部，朝后，用于后退避障

## 📦 数据格式

### E08 UART自动输出格式

根据官方文档，数据帧格式（10字节）：

```
帧头 | Data1_H | Data1_L | Data2_H | Data2_L | Data3_H | Data3_L | Data4_H | Data4_L | SUM
0xFF |  接口1高  |  接口1低  |  接口2高  |  接口2低  |  接口3高  |  接口3低  |  接口4高  |  接口4低  | 校验和
```

**校验和计算**:
```
SUM = (0xFF + Data1_H + Data1_L + ... + Data4_L) & 0x00FF
```

**距离解析**:
```
接口1距离 = (Data1_H << 8) | Data1_L  (单位：毫米)
接口2距离 = (Data2_H << 8) | Data2_L  (单位：毫米)
接口3距离 = (Data3_H << 8) | Data3_L  (单位：毫米)
接口4距离 = (Data4_H << 8) | Data4_L  (单位：毫米)

距离(米) = 原始值 / 1000.0
```

**示例数据**:
```
FF 07 A1 00 5F 00 D5 0F 0F F9

解析:
- 帧头: 0xFF
- 接口1: 0x07A1 = 1953mm = 1.953m
- 接口2: 0x005F = 95mm = 0.095m
- 接口3: 0x00D5 = 213mm = 0.213m
- 接口4: 0x0F0F = 3855mm = 3.855m
- 校验和: 0xF9
```

## 🚀 快速启动

### 1. 编译

```bash
cd ~/wheeltec_ros2
colcon build --packages-select wheeltec_csb
source install/setup.bash
```

### 2. 查找串口

```bash
# 查看可用串口
ls -la /dev/ttyUSB*
ls -la /dev/ttyCH343USB*

# 或使用
dmesg | grep tty
```

### 3. 启动系统

#### 方法1：只启动传感器（测试用）

```bash
ros2 launch wheeltec_csb csb_ultrasonic.launch.py serial_port:=/dev/ttyUSB0
```

#### 方法2：启动完整系统（底盘+避障）

```bash
ros2 launch wheeltec_csb csb_robot_with_avoidance.launch.py serial_port:=/dev/ttyUSB0
```

### 4. 测试

```bash
# 查看传感器数据
ros2 topic echo /ultrasonic/front
ros2 topic echo /ultrasonic/middle
ros2 topic echo /ultrasonic/back

# 发送测试命令
ros2 topic pub /cmd_vel_raw geometry_msgs/Twist '{linear: {x: 0.3}}' -r 10
```

## 📊 ROS2话题

### 发布的话题

- `/ultrasonic/front` (sensor_msgs/Range): 前方雷达数据
- `/ultrasonic/middle` (sensor_msgs/Range): 中部雷达数据
- `/ultrasonic/back` (sensor_msgs/Range): 后方雷达数据
- `/cmd_vel` (geometry_msgs/Twist): 避障后的速度命令
- `/obstacle_detected` (std_msgs/Bool): 障碍物检测状态

### 订阅的话题

- `/cmd_vel_raw` (geometry_msgs/Twist): 原始速度命令（避障前）

## ⚙️ 传感器融合避障策略

### 🔄 融合原理

采用**智能传感器融合**策略，三个雷达协同工作：

- **前方传感器**: 主要检测前方障碍物
- **中部传感器**: 辅助检测，提高覆盖范围
- **后方传感器**: 检测后方障碍物，后退时使用

### 📍 不同运动模式的融合策略

#### 1. 前进模式 (`linear.x > 0`)

```
权重分配：
- 前方传感器：1.0（主要）
- 中部传感器：0.8（辅助）
- 后方传感器：0.3（参考）

决策距离 = min(前方距离, 中部距离)
```

**避障行为**:
- `< 0.25m` (紧急): 立即停止 + 智能转向
- `< 0.40m` (安全): 停止 + 转向避障
- `< 0.80m` (警告): 减速 + 轻微转向
- `> 0.80m` (正常): 正常通过

**智能转向**: 
- 如果中部距离 < 前方距离 → 右转
- 否则 → 左转

#### 2. 后退模式 (`linear.x < 0`)

```
权重分配：
- 后方传感器：1.0（主要）
- 前方传感器：0.3（参考）
- 中部传感器：0.3（参考）

决策距离 = 后方距离
```

**避障行为**:
- `< 0.25m` (紧急): 立即停止
- `< 0.40m` (安全): 停止
- `< 0.80m` (警告): 减速
- `> 0.80m` (正常): 正常通过

#### 3. 原地转向模式 (`|angular.z| > 0.1`)

```
全方位监控：
决策距离 = min(前方, 中部, 后方)
```

**避障行为**:
- `< 0.25m`: 停止转向
- `< 0.40m`: 减速转向
- `> 0.40m`: 正常转向

### 🎯 融合优势

✅ **360°全方位感知**: 三个雷达覆盖前、中、后
✅ **智能权重分配**: 根据运动方向动态调整传感器权重
✅ **智能转向决策**: 根据障碍物位置选择最优转向方向
✅ **平滑避障**: 多级距离阈值，从警告→减速→停止→转向
✅ **无死锁**: 融合策略避免前后传感器冲突

## 🔍 调试

### 查看原始串口数据

```bash
# 安装minicom
sudo apt-get install minicom

# 监听串口
sudo minicom -D /dev/ttyUSB0 -b 9600
```

### 查看节点日志

```bash
# 实时日志
ros2 run wheeltec_csb e08_ultrasonic_node --ros-args --log-level debug

# 历史日志
cat ~/.ros/log/*/e08_ultrasonic_node*.log
```

### 验证校验和

文档示例：
```python
data = [0xFF, 0x07, 0xA1, 0x00, 0x5F, 0x00, 0xD5, 0x0F, 0x0F]
checksum = sum(data) & 0x00FF  # = 0xF9
print(f"校验和: 0x{checksum:02X}")
```

## 📝 参数配置

编辑 `config/e08_ultrasonic_params.yaml`:

```yaml
e08_ultrasonic_node:
  ros__parameters:
    serial_port: "/dev/ttyUSB0"    # E08串口
    serial_baudrate: 9600           # 波特率
    publish_rate: 10.0              # 发布频率

csb_avoidance_node:
  ros__parameters:
    safety_distance: 0.40           # 安全距离
    warning_distance: 0.80          # 警告距离
    emergency_distance: 0.25        # 紧急距离
    avoidance_angular_vel: 0.8      # 避障转向速度
```

## 🛠️ 故障排查

### 1. 串口无法打开

```bash
# 检查权限
sudo chmod 666 /dev/ttyUSB0

# 或添加用户到dialout组
sudo usermod -a -G dialout $USER
# 需要重新登录
```

### 2. 没有数据

- 检查E08电源是否接通
- 检查E08工作模式（应为UART自动输出）
- 检查波特率是否为9600
- 查看原始串口数据（使用minicom）

### 3. 校验和错误

- 确认E08固件版本
- 检查数据帧格式是否正确
- 查看DEBUG日志了解详细错误

### 4. 避障不工作

```bash
# 检查传感器数据是否正常
ros2 topic echo /ultrasonic/front

# 检查是否收到命令
ros2 topic echo /cmd_vel_raw

# 检查避障输出
ros2 topic echo /cmd_vel
```

## 📚 相关文档

- [DYP-A21数据手册](docs/DYP-A21_datasheet.pdf)
- [E08转接模组说明](docs/E08_module_guide.pdf)
- [ROS2 sensor_msgs/Range](https://docs.ros2.org/foxy/api/sensor_msgs/msg/Range.html)

## 🎯 下一步计划

- [ ] 添加传感器融合算法
- [ ] 实现更智能的避障路径规划
- [ ] 支持动态参数调整
- [ ] 添加可视化工具（RViz插件）
- [ ] 支持更多E08工作模式

---

**开发者**: Wheeltec
**版本**: 1.0.0
**最后更新**: 2025-10-10



