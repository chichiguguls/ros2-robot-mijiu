# 🚀 从这里开始 - 一拖四超声波雷达

## 🎉 欢迎使用 Wheeltec CSB 一拖四超声波雷达系统！

这是一个基于 **E08四合一转接模组** + **3个DYP-A21超声波雷达** 的智能避障系统。

---

## 📦 你已经有了什么

### ✅ 已配置完成

1. **串口设备**: 默认使用 `/dev/ultrasonic`
2. **启动文件**: 已配置两个launch文件
3. **配置参数**: 已优化避障参数
4. **测试脚本**: 交互式测试工具
5. **完整文档**: 使用指南和参考手册

### 📁 重要文件

```
wheeltec_csb/
├── 🎯 START_HERE_一拖四雷达.md    (本文件，从这里开始！)
├── 📖 一拖四雷达使用指南.md        (完整使用说明)
├── ⚡ 快速参考.md                  (常用命令速查)
├── ✅ 配置完成说明.md              (配置详情)
│
├── launch/
│   ├── csb_ultrasonic.launch.py            (仅雷达)
│   └── csb_robot_with_avoidance.launch.py  (完整系统)
│
├── config/
│   └── e08_ultrasonic_params.yaml  (参数配置)
│
└── scripts/
    └── test_ultrasonic.sh          (测试脚本)
```

---

## 🚦 快速入门（3步）

### 第1步: 编译

```bash
cd ~/wheeltec_ros2
colcon build --packages-select wheeltec_csb
source install/setup.bash
```

### 第2步: 检查串口

```bash
# 确认串口存在
ls -la /dev/ultrasonic

# 如果不存在，查看可用串口
ls -la /dev/ttyUSB*

# 修改权限（如果需要）
sudo chmod 666 /dev/ultrasonic
```

### 第3步: 启动测试

```bash
# 使用交互式测试脚本（推荐！）
bash src/wheeltec_csb/scripts/test_ultrasonic.sh
```

**测试菜单**:
```
1) 仅启动超声波雷达（测试传感器）
2) 启动完整系统（底盘+超声波避障）
3) 查看雷达实时数据
4) 发送前进测试命令
5) 发送后退测试命令
6) 诊断E08硬件
```

---

## 🎮 两种使用模式

### 模式A: 仅传感器（测试用）

**用途**: 测试雷达硬件，查看数据

```bash
ros2 launch wheeltec_csb csb_ultrasonic.launch.py
```

**发布的话题**:
- `/ultrasonic/front` - 前方雷达
- `/ultrasonic/middle` - 中部雷达
- `/ultrasonic/back` - 后方雷达

**查看数据**:
```bash
# 新终端
ros2 topic echo /ultrasonic/front
```

---

### 模式B: 完整系统（实际使用）

**用途**: 底盘驱动 + 智能避障

```bash
ros2 launch wheeltec_csb csb_robot_with_avoidance.launch.py
```

**数据流**:
```
用户命令 → /cmd_vel_raw → [智能避障] → /cmd_vel → 底盘
                              ↑
                    [传感器融合算法]
                              ↑
                    前方+中部+后方雷达
```

**测试避障**:
```bash
# 新终端：发送前进命令
ros2 topic pub /cmd_vel_raw geometry_msgs/Twist '{linear: {x: 0.3}}' -r 10

# 用手在雷达前挥动，观察机器人自动减速/停止/转向
```

---

## 🎯 核心特性

### ✨ 智能传感器融合

不同于传统的前后分离，采用**动态权重融合**：

**前进时**:
- 前方雷达: 权重1.0 (主要)
- 中部雷达: 权重0.8 (辅助)
- 后方雷达: 权重0.3 (参考)
- → 智能转向（根据障碍物位置自动选择左右）

**后退时**:
- 后方雷达: 权重1.0 (主要)
- 前中雷达: 权重0.3 (参考)
- → 避免误停止

**转向时**:
- 全方位监控 (权重1.0)
- → 360°安全

### 🛡️ 多级避障

| 距离范围 | 机器人行为 | 视觉效果 |
|---------|-----------|---------|
| > 0.80m | ✅ 正常通过 | 🟢 绿灯 |
| 0.40-0.80m | ⚠️ 警告减速 | 🟡 黄灯 |
| 0.25-0.40m | 🛑 安全停止+转向 | 🟠 橙灯 |
| < 0.25m | 🚨 紧急停止+智能转向 | 🔴 红灯 |

### 🧠 智能转向

```
场景1: 障碍物偏左
前: 0.50m, 中: 0.30m → 右转 ↷

场景2: 障碍物偏右/居中
前: 0.30m, 中: 0.50m → 左转 ↶
```

---

## 📡 话题说明

### 输入话题

| 话题 | 类型 | 说明 |
|------|------|------|
| `/cmd_vel_raw` | Twist | 原始速度命令（避障前） |

### 输出话题

| 话题 | 类型 | 说明 |
|------|------|------|
| `/ultrasonic/front` | Range | 前方雷达距离 |
| `/ultrasonic/middle` | Range | 中部雷达距离 |
| `/ultrasonic/back` | Range | 后方雷达距离 |
| `/cmd_vel` | Twist | 避障后速度命令 |
| `/obstacle_detected` | Bool | 障碍物检测状态 |

---

## 🔧 参数调整

### 常用参数

编辑 `config/e08_ultrasonic_params.yaml`:

```yaml
csb_avoidance_node:
  ros__parameters:
    # 避障距离（根据实际环境调整）
    safety_distance: 0.40      # 安全停止距离
    warning_distance: 0.80     # 开始减速距离
    emergency_distance: 0.25   # 紧急停止距离
    
    # 转向速度（根据机器人性能调整）
    avoidance_angular_vel: 0.8  # 避障转向角速度
    
    # 传感器权重（根据传感器位置调整）
    sensor_weights:
      front: 1.0
      middle: 0.8   # 可调 0.5-1.0
      back: 1.0
```

**修改后记得重新编译**:
```bash
cd ~/wheeltec_ros2
colcon build --packages-select wheeltec_csb
source install/setup.bash
```

---

## 🛠️ 常见问题

### ❌ 串口打不开

```bash
# 错误: Failed to open serial port /dev/ultrasonic

# 解决:
sudo chmod 666 /dev/ultrasonic

# 或查找实际串口
ls -la /dev/ttyUSB*

# 然后手动指定
ros2 launch wheeltec_csb csb_ultrasonic.launch.py serial_port:=/dev/ttyUSB0
```

### ❌ 没有数据

```bash
# 1. 检查E08是否上电
# 2. 检查串口连接
ls -la /dev/ultrasonic

# 3. 查看节点状态
ros2 node list | grep e08

# 4. 查看话题
ros2 topic list | grep ultrasonic

# 5. 使用诊断工具
bash src/wheeltec_csb/scripts/test_ultrasonic.sh
# 选择: 6) 诊断E08硬件
```

### ❌ 避障不工作

```bash
# 1. 确认传感器有数据
ros2 topic hz /ultrasonic/front
# 应该是 10Hz

# 2. 确认避障已启用
ros2 param get /csb_avoidance_node enable_avoidance
# 应该是 true

# 3. 查看避障输出
ros2 topic echo /cmd_vel

# 4. 查看日志
ros2 run wheeltec_csb csb_avoidance_node --ros-args --log-level debug
```

---

## 📚 文档导航

### 🎯 推荐阅读顺序

1. **START_HERE_一拖四雷达.md** (本文档) ← 你在这里！
2. **快速参考.md** - 常用命令速查卡
3. **一拖四雷达使用指南.md** - 完整使用说明
4. **配置完成说明.md** - 配置详情
5. **FUSION_STRATEGY.md** - 融合策略详解（进阶）
6. **PROJECT_SUMMARY.md** - 项目总结（开发者）

### 📖 根据场景选择

| 场景 | 推荐文档 |
|------|---------|
| 🆕 第一次使用 | 本文档 |
| ⚡ 快速查命令 | `快速参考.md` |
| 📖 详细教程 | `一拖四雷达使用指南.md` |
| 🔧 参数调整 | `配置完成说明.md` |
| 🧠 理解算法 | `FUSION_STRATEGY.md` |
| 💻 二次开发 | `PROJECT_SUMMARY.md` |

---

## 🎬 下一步行动

### ✅ 立即可做

1. **运行测试脚本**
   ```bash
   cd ~/wheeltec_ros2
   bash src/wheeltec_csb/scripts/test_ultrasonic.sh
   ```

2. **查看实时数据**
   ```bash
   # 终端1: 启动雷达
   ros2 launch wheeltec_csb csb_ultrasonic.launch.py
   
   # 终端2: 查看数据
   ros2 topic echo /ultrasonic/front
   ```

3. **测试避障功能**
   ```bash
   # 终端1: 启动完整系统
   ros2 launch wheeltec_csb csb_robot_with_avoidance.launch.py
   
   # 终端2: 发送命令
   ros2 topic pub /cmd_vel_raw geometry_msgs/Twist '{linear: {x: 0.3}}' -r 10
   ```

### 📝 可选任务

- [ ] 根据机器人尺寸调整传感器位置参数
- [ ] 根据运动性能调整避障距离
- [ ] 根据环境特点调整转向速度
- [ ] 记录测试数据用于分析

---

## 💡 使用技巧

### 1. 快速查看距离

```bash
# 循环显示前方距离
watch -n 0.1 "ros2 topic echo /ultrasonic/front --once | grep 'range:'"
```

### 2. 记录测试数据

```bash
# 记录1分钟的超声波数据
ros2 bag record -o test_$(date +%Y%m%d_%H%M%S) \
  /ultrasonic/front /ultrasonic/middle /ultrasonic/back \
  --duration 60
```

### 3. 多终端监控

```bash
# 终端1: 启动系统
ros2 launch wheeltec_csb csb_robot_with_avoidance.launch.py

# 终端2: 监控前方
watch -n 0.1 "ros2 topic echo /ultrasonic/front --once"

# 终端3: 监控避障输出
ros2 topic echo /cmd_vel

# 终端4: 发送命令
ros2 topic pub /cmd_vel_raw geometry_msgs/Twist '{linear: {x: 0.3}}' -r 10
```

---

## 🎯 性能指标

| 指标 | 数值 |
|------|------|
| 检测范围 | 0.02m ~ 4m |
| 更新频率 | 10 Hz |
| 响应延迟 | < 100ms |
| 紧急停止距离 | 0.25m |
| 警告距离 | 0.80m |

---

## 🌟 系统优势

✅ **360°全方位感知** - 三传感器覆盖前中后  
✅ **智能传感器融合** - 动态权重分配  
✅ **平滑避障** - 多级渐进式响应  
✅ **智能转向** - 根据障碍物位置自适应  
✅ **无死锁** - 前后分离策略  
✅ **高可靠** - 校验和+超时+冗余保护  
✅ **易调试** - 完善的诊断工具  

---

## 📞 获取帮助

### 遇到问题？

1. **查看文档**: `一拖四雷达使用指南.md` → 故障排查章节
2. **运行诊断**: `bash scripts/test_ultrasonic.sh` → 选择6
3. **查看日志**: `ros2 run wheeltec_csb ... --log-level debug`
4. **检查硬件**: 确认E08上电、串口连接正常

### 常用资源

- `快速参考.md` - 命令速查
- `一拖四雷达使用指南.md` - 完整教程
- `FUSION_STRATEGY.md` - 算法详解

---

## 🎉 开始使用吧！

```bash
# 第一步：进入工作空间
cd ~/wheeltec_ros2

# 第二步：运行测试脚本
bash src/wheeltec_csb/scripts/test_ultrasonic.sh

# 选择菜单项，开始体验！
```

---

**祝你使用愉快！🚀**

有任何问题，请查阅 `一拖四雷达使用指南.md` 获取详细帮助。

