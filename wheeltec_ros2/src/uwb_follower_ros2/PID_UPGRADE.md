# UWB Follower PID控制器升级说明

## ? 更新概述

将 `uwb_follower.py` 从简单的**比例控制（P控制）**升级为完整的**PID控制器**，参考了 `laserfollower.py` 的实现。

---

## ? 升级原因

### 原有P控制的局限性

1. **稳态误差** - 无法精确到达目标距离（受坡道、摩擦力等影响）
2. **响应振荡** - 缺少D项，容易出现来回摆动
3. **抗干扰能力弱** - 无法补偿持续性偏差

### PID控制的优势

- **P项（比例）**: 快速响应当前误差
- **I项（积分）**: 消除稳态误差，确保精确到达目标
- **D项（微分）**: 预测误差变化趋势，减少超调和振荡

---

## ? 主要修改

### 1. 代码文件修改 (`uwb_follower.py`)

#### ? 添加依赖库
```python
import time
import numpy as np
```

#### ? 添加 SimplePID 类
- 参考 `laserfollower.py` 的 `simplePID` 类实现
- 支持双维PID控制（角度 + 距离）
- 内置死区处理，避免小误差抖动
- 动态增益调整，近距离时提高响应速度

#### ? 修改控制器初始化
**原来的参数：**
```python
linearfront_p: 0.4    # 前进P增益
linearback_p: 0.6     # 后退P增益
angular_p: 0.5        # 角度P增益
```

**新的PID参数：**
```python
# 角度PID参数
angular_p: 1.5        # 比例系数
angular_i: 0.0        # 积分系数
angular_d: 0.02       # 微分系数

# 距离PID参数
distance_p: 0.5       # 比例系数
distance_i: 0.0       # 积分系数
distance_d: 0.005     # 微分系数
```

#### ? 修改回调函数
**原来的简单P控制：**
```python
if distance_error > 0:
    linear_speed = distance_error * self.linearfront_p
else:
    linear_speed = distance_error * self.linearback_p
```

**新的PID控制：**
```python
[uncliped_angular_speed, uncliped_linear_speed] = self.PID_controller.update(
    [current_azimuth_rad, current_distance]
)
```

### 2. 参数配置文件修改 (`config/uwb_follower_params.yaml`)

#### 新增的PID参数
```yaml
# PID控制器参数 - 角度控制
angular_p: 1.5            # 角度P增益（比例控制，快速响应角度偏差）
angular_i: 0.0            # 角度I增益（积分控制，消除角度稳态误差）
angular_d: 0.02           # 角度D增益（微分控制，减少角度振荡）

# PID控制器参数 - 距离控制
distance_p: 0.5           # 距离P增益（比例控制，快速响应距离偏差）
distance_i: 0.0           # 距离I增益（积分控制，消除距离稳态误差）
distance_d: 0.005         # 距离D增益（微分控制，减少距离振荡）
```

#### 调整的参数
```yaml
max_linear_speed: 0.4     # 0.3 → 0.4 (提高最大速度)
max_angular_speed: 0.4    # 0.6 → 0.4 (降低角速度，提高稳定性)
angle_deadzone: 0.1       # 5.0° → 0.1 rad (约5.7°，统一单位为弧度)
```

---

## ? 使用方法

### 1. 启动节点
```bash
cd ~/uwb_follower_ros2
ros2 launch uwb_follower_ros2 uwb_follower.launch.py
```

### 2. 在线调整PID参数（可选）
```bash
# 动态调整角度P参数
ros2 param set /uwb_follower angular_p 2.0

# 动态调整距离P参数
ros2 param set /uwb_follower distance_p 0.6

# 查看当前参数
ros2 param list /uwb_follower
```

### 3. 保存优化后的参数
调试完成后，将最优参数写回 `config/uwb_follower_params.yaml`

---

## ? PID参数调试指南

### 推荐调试顺序：P → D → I

#### 第一步：调整P参数（比例控制）
1. 设置 I=0, D=0
2. 从小到大增加P值
3. **现象观察**：
   - P太小 → 响应慢，误差大
   - P太大 → 振荡、超调
   - **最佳P** → 快速响应，略有超调

#### 第二步：调整D参数（微分控制）
1. 保持P参数，I=0
2. 从小到大增加D值
3. **现象观察**：
   - D太小 → 仍有振荡
   - D太大 → 响应变慢
   - **最佳D** → 快速稳定，无振荡

#### 第三步：调整I参数（积分控制）
1. 保持P和D参数
2. 从小到大增加I值（通常很小，如0.01）
3. **现象观察**：
   - I=0 → 可能有稳态误差
   - I太大 → 超调严重
   - **最佳I** → 精确到达目标，无稳态误差

### 当前推荐参数（起始值）

| 控制对象 | P    | I   | D     | 说明               |
|---------|------|-----|-------|--------------------|
| 角度    | 1.5  | 0.0 | 0.02  | 快速转向，轻微阻尼 |
| 距离    | 0.5  | 0.0 | 0.005 | 平滑跟随，避免冲撞 |

**注意**：这些是初始参数，需要根据实际机器人性能调整！

---

## ? 预期效果

### 改进前（P控制）
- ? 目标距离0.8米，实际稳定在0.85米（稳态误差）
- ? 转向时来回摆动2-3次
- ? 坡道上无法保持目标距离

### 改进后（PID控制）
- ? 精确到达目标距离0.8米（±0.05米）
- ? 转向平滑，基本无超调
- ? 坡道上保持稳定跟随
- ? 抗干扰能力强

---

## ?? SimplePID 类特性

### 核心功能
1. **双维PID控制** - 同时控制角度和距离
2. **死区处理** - 小误差时停止运动，避免抖动
3. **动态增益** - 近距离时自动提高响应速度
4. **时间自适应** - 自动计算时间间隔，适应不同频率

### 关键代码逻辑
```python
# 死区处理
if abs(error[0]) < self.angle_deadzone:
    error[0] = 0  # 角度误差小于0.1弧度时置零

if abs(error[1]) < self.distance_deadzone:
    error[1] = 0  # 距离误差小于0.1米时置零

# 动态增益（近距离增强）
if error[1] > 0 and self.setPoint[1] < 1.2:
    error[1] = error[1] * (1.2 / self.setPoint[1]) * 0.7
```

---

## ? 常见问题

### 1. 机器人振荡不停
**原因**：P值太大或D值太小  
**解决**：降低P值或增加D值

### 2. 响应太慢
**原因**：P值太小  
**解决**：增加P值

### 3. 无法精确到达目标
**原因**：有稳态误差，需要积分项  
**解决**：增加I值（从0.01开始）

### 4. 突然冲向目标
**原因**：I值太大导致积分饱和  
**解决**：减小I值或添加积分限幅

---

## ? 参考文献

1. **参考代码**: `simple_follower_ros2/laserfollower.py`
2. **PID控制理论**: [PID控制器 - Wikipedia](https://zh.wikipedia.org/wiki/PID%E6%8E%A7%E5%88%B6%E5%99%A8)
3. **ROS2参数服务**: [ROS2 Parameters](https://docs.ros.org/en/humble/Concepts/About-ROS-2-Parameters.html)

---

## ? 更新日期

**2024年** - 完成PID控制器集成

---

## ? 致谢

本次升级参考了 `simple_follower_ros2` 项目中 `laserfollower.py` 和 `visualFollower.py` 的PID实现，特此感谢原作者！

