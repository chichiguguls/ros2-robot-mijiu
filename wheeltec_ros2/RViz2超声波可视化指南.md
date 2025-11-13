# RViz2 超声波可视化完整指南

> **目的**：在RViz2中查看超声波数据，验证融合系统是否正常工作

---

## 🎨 方法1：快速可视化（推荐）

### 步骤1：启动系统

```bash
# 启动融合导航系统
ros2 launch wheeltec_nav2 nav2_with_ultrasonic_fusion.launch.py serial_port:=/dev/ultrasonic
```

### 步骤2：打开RViz2

```bash
# 新开一个终端
rviz2
```

### 步骤3：添加超声波显示

#### 3.1 添加原始超声波Range数据（可选）

点击左下角 **"Add"** 按钮 → 选择 **"By topic"** 标签：

```
展开话题列表：
├─ /ultrasonic
│  ├─ /front (sensor_msgs/Range)    ← 勾选
│  ├─ /middle (sensor_msgs/Range)   ← 勾选
│  └─ /back (sensor_msgs/Range)     ← 勾选
```

**显示效果**：3个圆锥形的检测范围可视化

**配置建议**：
- Color: 设置不同颜色（前-红，中-绿，后-蓝）
- Alpha: 0.3（半透明）

#### 3.2 添加虚拟LaserScan（⭐ 重点）

点击 **"Add"** → **"By topic"**：

```
展开话题列表：
├─ /ultrasonic_scan (sensor_msgs/LaserScan)  ← ⭐ 勾选这个
```

**显示效果**：绿色点云（超声波转换的虚拟激光扫描）

**配置建议**：
- Topic: `/ultrasonic_scan`
- Size (m): 0.05（点的大小）
- Style: Points（点）或 Flat Squares（方块）
- Color Transformer: FlatColor
- Color: **绿色** (0, 255, 0)
- Alpha: 1.0（不透明）

#### 3.3 添加真实激光雷达（对比）

点击 **"Add"** → **"By topic"**：

```
├─ /scan (sensor_msgs/LaserScan)  ← 勾选
```

**配置建议**：
- Color: **红色** (255, 0, 0)
- Size: 0.03
- Alpha: 1.0

#### 3.4 添加局部代价地图（验证融合）

点击 **"Add"** → **"By topic"**：

```
├─ /local_costmap
│  └─ /costmap (nav_msgs/OccupancyGrid)  ← 勾选
```

**配置建议**：
- Color Scheme: costmap（默认）
- Alpha: 0.7（半透明，可以看到下面的点云）

---

## 🔍 方法2：验证超声波是否工作

### 检查清单

#### ✅ 步骤1：检查话题是否存在

```bash
# 新开终端
ros2 topic list | grep ultrasonic
```

**期望输出**：
```
/ultrasonic/back
/ultrasonic/front
/ultrasonic/middle
/ultrasonic_scan    ← ⭐ 虚拟LaserScan
```

#### ✅ 步骤2：查看数据是否正常

```bash
# 查看前部超声波
ros2 topic echo /ultrasonic/front --field range --once

# 查看虚拟LaserScan
ros2 topic echo /ultrasonic_scan --once
```

**期望**：
- `/ultrasonic/front`: 显示距离值（0.02-4.0m）
- `/ultrasonic_scan`: 有LaserScan数据

#### ✅ 步骤3：检查数据频率

```bash
ros2 topic hz /ultrasonic_scan
```

**期望**：`average rate: 10.0` (或接近10Hz)

#### ✅ 步骤4：检查Nav2是否使用超声波

```bash
ros2 param get /local_costmap/local_costmap observation_sources
```

**期望输出**：
```
String value is: scan ultrasonic_scan
```

---

## 🎯 RViz2 完整配置步骤（图文）

### 配置界面说明

```
┌─────────────────────────────────────────────────────┐
│ RViz2 界面布局                                      │
├─────────────────────────────────────────────────────┤
│                                                     │
│  左侧面板（Displays）        │   右侧（3D视图）    │
│  ─────────────────────────   │   ─────────────────  │
│  ✓ Grid                      │                     │
│  ✓ TF                        │       🤖            │
│  ✓ RobotModel               │      ╱│╲            │
│  ✓ Map                       │     ╱ │ ╲           │
│  ⭐ LaserScan (/scan)        │    🔴 🟢 🔵 ← 点云  │
│     - Color: 红色            │                     │
│  ⭐ LaserScan (/ultrasonic_scan) │               │
│     - Color: 绿色            │                     │
│  ⭐ Map (/local_costmap/costmap) │              │
│                              │                     │
│  底部：[Add] [Remove]        │                     │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### 详细步骤

#### 1. 设置Fixed Frame

在顶部 **Global Options** 中：
- Fixed Frame: `map` 或 `odom`

#### 2. 添加TF（坐标系）

- Add → By display type → TF → OK
- 展开TF，勾选 `Show Names`（显示坐标系名称）

**验证**：应该看到：
```
map → odom → base_link → laser_link
                       → ultrasonic_front_link
                       → ultrasonic_middle_link
                       → ultrasonic_back_link
```

#### 3. 添加机器人模型

- Add → By display type → RobotModel → OK

#### 4. 添加激光雷达（红色）

- Add → By topic → /scan → LaserScan → OK
- 在左侧展开 LaserScan
  - Size (m): 0.03
  - Style: Flat Squares
  - Color Transformer: FlatColor
  - Color: **红色** (255, 0, 0)

#### 5. 添加超声波虚拟扫描（绿色）⭐

- Add → By topic → /ultrasonic_scan → LaserScan → OK
- 在左侧展开 LaserScan (2)  ← 第二个LaserScan
  - Size (m): 0.05
  - Style: Flat Squares
  - Color Transformer: FlatColor
  - Color: **绿色** (0, 255, 0)
  - Alpha: 1.0

#### 6. 添加局部代价地图

- Add → By topic → /local_costmap/costmap → Map → OK
- 配置：
  - Color Scheme: costmap
  - Alpha: 0.7
  - Draw Behind: false

#### 7. 调整视角

- 在3D视图中：
  - 鼠标滚轮：缩放
  - 鼠标中键拖动：平移
  - Shift+鼠标左键：旋转视角

**建议视角**：俯视图（从上往下看）
- 点击顶部工具栏的 **"Top Down View"** 或
- 按键盘 `T`

---

## 🧪 测试超声波是否工作

### 测试1：近距离障碍物测试

**操作**：
1. 在机器人前方0.5米处放置障碍物（如纸箱）
2. 观察RViz2

**期望看到**：
- ✅ **绿色点云**（/ultrasonic_scan）在障碍物位置出现
- ✅ **红色点云**（/scan）也可能检测到
- ✅ **代价地图**在障碍物处标记为红色/黑色（障碍）

**示意图**：
```
侧视图：

纸箱 ▄  ← 0.5m → [🤖]
     ▀            
     
RViz2显示：
     🟢 ← 绿色点云（超声波检测到）
     🔴 ← 红色点云（激光检测到）
```

### 测试2：低矮障碍物测试（超声波优势）

**操作**：
1. 在机器人前方放置低矮物体（高度<20cm，如水瓶）
2. 观察RViz2

**期望看到**：
- ✅ **绿色点云**明显显示水瓶位置
- ⚠️ **红色点云**可能检测不到（激光高度盲区）
- ✅ **代价地图**标记障碍（说明超声波融合成功！）

**这就是融合的价值**：激光看不到，超声波补充！

### 测试3：紧邻墙壁测试（验证改进）

**操作**：
1. 将机器人前部紧邻墙壁（5-10cm）
2. 观察RViz2

**期望看到**：
- ✅ **绿色点云**在前方5-10cm处显示墙壁
- ✅ 墙壁**没有被过滤**（验证防自身识别改进生效）
- ✅ **代价地图**标记墙壁

**如果看不到绿色点云**：
- ❌ 说明墙壁被误过滤了
- 需要检查代码或调整 `shrink_margin`

---

## 🎬 实时监控脚本

我为您创建一个实时监控脚本：

```bash
#!/bin/bash
# 实时显示超声波数据

echo "超声波实时监控"
echo "按 Ctrl+C 停止"
echo ""

while true; do
    clear
    echo "======================================"
    echo "  超声波传感器实时数据"
    echo "======================================"
    echo ""
    
    # 前部
    front=$(timeout 0.5 ros2 topic echo /ultrasonic/front --field range --once 2>/dev/null)
    echo "前部传感器: ${front:-N/A} m"
    
    # 中部
    middle=$(timeout 0.5 ros2 topic echo /ultrasonic/middle --field range --once 2>/dev/null)
    echo "中部传感器: ${middle:-N/A} m"
    
    # 后部
    back=$(timeout 0.5 ros2 topic echo /ultrasonic/back --field range --once 2>/dev/null)
    echo "后部传感器: ${back:-N/A} m"
    
    echo ""
    echo "虚拟LaserScan话题: /ultrasonic_scan"
    
    # 检查融合状态
    sources=$(ros2 param get /local_costmap/local_costmap observation_sources 2>/dev/null)
    if [[ "$sources" == *"ultrasonic_scan"* ]]; then
        echo "融合状态: ✅ 已启用"
    else
        echo "融合状态: ❌ 未启用"
    fi
    
    sleep 1
done
```

保存为 `monitor_ultrasonic_realtime.sh`，然后：

```bash
chmod +x monitor_ultrasonic_realtime.sh
./monitor_ultrasonic_realtime.sh
```

---

## 🎨 推荐的RViz2配置

### 最小配置（快速查看）

```
显示项：
├─ Grid
├─ TF
├─ RobotModel
├─ LaserScan (/scan) - 红色
└─ LaserScan (/ultrasonic_scan) - 绿色  ⭐
```

### 完整配置（验证融合）

```
显示项：
├─ Grid
├─ TF
├─ RobotModel
├─ Map (/map) - 全局地图
├─ LaserScan (/scan) - 红色
├─ LaserScan (/ultrasonic_scan) - 绿色  ⭐
├─ Map (/local_costmap/costmap) - 融合后代价地图  ⭐
├─ Path (/plan) - 规划路径
└─ Path (/local_plan) - 局部路径
```

### 调试配置（详细信息）

```
显示项：
├─ ... (上述所有)
├─ Range (/ultrasonic/front) - 前部超声波范围
├─ Range (/ultrasonic/middle) - 中部超声波范围
├─ Range (/ultrasonic/back) - 后部超声波范围
└─ Map (/global_costmap/costmap) - 全局代价地图
```

---

## 💾 保存RViz配置

### 保存配置文件

1. 配置好所有显示项后
2. 点击顶部菜单：**File → Save Config As...**
3. 保存为：`~/wheeltec_ros2/ultrasonic_fusion.rviz`

### 下次快速加载

```bash
rviz2 -d ~/wheeltec_ros2/ultrasonic_fusion.rviz
```

或者在启动文件中添加：

```python
# 在 nav2_with_ultrasonic_fusion.launch.py 中添加
rviz_node = Node(
    package='rviz2',
    executable='rviz2',
    arguments=['-d', os.path.join(nav2_dir, 'rviz', 'ultrasonic_fusion.rviz')]
)
```

---

## 🐛 常见问题排查

### 问题1：RViz2中看不到绿色点云

**排查步骤**：

```bash
# 1. 检查话题是否存在
ros2 topic list | grep ultrasonic_scan

# 2. 检查是否有数据
ros2 topic echo /ultrasonic_scan --once

# 3. 检查转换节点是否运行
ros2 node list | grep ultrasonic_to_laserscan

# 4. 检查数据频率
ros2 topic hz /ultrasonic_scan
```

**解决方案**：
- 如果话题不存在：检查转换节点是否启动
- 如果无数据：检查E08节点是否正常
- 如果频率为0：检查原始超声波数据

### 问题2：代价地图没有超声波障碍物

**排查**：

```bash
ros2 param get /local_costmap/local_costmap observation_sources
```

**期望**：`scan ultrasonic_scan`

**解决**：
- 如果只有 `scan`：参数文件未正确加载
- 重新启动时指定参数文件

### 问题3：绿色点云一闪一闪

**原因**：数据更新不稳定

**解决**：增大 `observation_persistence`

```yaml
# param_senior_diff.yaml
ultrasonic_scan:
  observation_persistence: 1.0  # 从0.5增大到1.0
```

---

## ✅ 验证成功的标准

当您在RViz2中看到以下现象时，说明融合系统工作正常：

1. ✅ **绿色点云**（超声波）在机器人周围1米范围内显示
2. ✅ **红色点云**（激光）在更远范围显示
3. ✅ 放置障碍物时，**绿色点云**立即出现
4. ✅ **代价地图**中障碍物位置同时有激光和超声波数据
5. ✅ 低矮障碍物（如水瓶）**绿色点云**能检测到，但**红色点云**可能检测不到
6. ✅ 机器人紧邻墙壁时，**绿色点云**仍能显示墙壁（不被过滤）

---

**祝您可视化成功！如有问题，请参考本指南逐步排查。** 🎉




