# Wheeltec Robot Nav2 导航系统 - 完整技术分析

> 分析日期：2025年10月18日  
> 项目路径：`D:\ros2机器人\wheeltec_ros2\src\wheeltec_robot_nav2`  
> ROS2版本：Humble

---

## 📋 目录

1. [项目概述](#1-项目概述)
2. [系统架构](#2-系统架构)
3. [Launch文件详细分析](#3-launch文件详细分析)
4. [参数配置系统](#4-参数配置系统)
5. [Nav2核心组件](#5-nav2核心组件)
6. [地图系统](#6-地图系统)
7. [启动流程](#7-启动流程)
8. [支持的机器人型号](#8-支持的机器人型号)
9. [故障排查指南](#9-故障排查指南)
10. [性能优化建议](#10-性能优化建议)

---

## 1. 项目概述

### 1.1 项目定位

`wheeltec_robot_nav2` 是基于 **ROS2 Navigation2 (Nav2)** 框架的移动机器人自主导航功能包，专为松灵科技（Wheeltec）系列移动机器人设计。

### 1.2 核心功能

| 功能模块 | 说明 |
|----------|------|
| **自主导航** | 基于已知地图的路径规划和跟踪 |
| **动态避障** | 实时检测并避开动态障碍物 |
| **定位** | AMCL（自适应蒙特卡洛定位） |
| **路径规划** | 全局规划器 + 局部规划器 |
| **地图管理** | 加载、使用预构建地图 |
| **多点导航** | 支持航点循环导航 |
| **传感器融合** | 激光雷达 + 超声波（可选） |

### 1.3 技术栈

```yaml
框架: ROS2 Humble
核心库: Navigation2 (Nav2)
编程语言: Python (Launch) + C++ (Nav2内核)
构建系统: CMake + ament_cmake
依赖包:
  - nav2_bringup: Nav2核心启动包
  - turn_on_wheeltec_robot: 底盘控制
  - wheeltec_lidar: 激光雷达驱动
  - wheeltec_ultrasonic: 超声波传感器（可选）
```

### 1.4 文件结构

```
wheeltec_robot_nav2/
├── CMakeLists.txt                 # CMake构建配置
├── package.xml                     # ROS2包定义
│
├── launch/                         # 启动文件目录
│   ├── wheeltec_nav2.launch.py              # 主启动文件 ⭐
│   ├── bringup_launch.py                    # Nav2核心启动
│   ├── wheeltec_nav2_with_ultrasonic.launch.py   # 集成超声波
│   ├── wheeltec_nav2_with_dual_ultrasonic.launch.py # 双超声波
│   └── save_map.launch.py                   # 地图保存
│
├── param/                          # 参数配置目录
│   └── wheeltec_params/            # 不同机器人型号参数
│       ├── param_senior_diff.yaml          # 高级差速模型 ⭐
│       ├── param_mini_diff.yaml            # 迷你差速模型
│       ├── param_senior_omni.yaml          # 全向轮模型
│       ├── param_mini_mec.yaml             # 麦克纳姆轮模型
│       └── ... (38个参数文件)
│
├── map/                            # 地图文件目录
│   ├── WHEELTEC.yaml               # 地图元数据
│   └── WHEELTEC.pgm                # 地图图像
│
├── rviz/                           # RViz配置
│   └── wheeltec.rviz               # 可视化配置文件
│
└── scripts/                        # 辅助脚本
    ├── nav_diagnostics.py          # 导航诊断
    ├── check_tf_status.py          # TF坐标检查
    ├── fix_nav_issues.sh           # 修复脚本
    └── test_simple_nav.py          # 导航测试
```

---

## 2. 系统架构

### 2.1 整体架构图

```
┌─────────────────────────────────────────────────────────────┐
│                    Wheeltec Nav2 系统架构                   │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │            用户层 (User Layer)                      │  │
│  │  ────────────────────────────────────────────────────│  │
│  │  • RViz2 可视化                                      │  │
│  │  • 命令行工具 (CLI)                                  │  │
│  │  • 自定义控制脚本                                    │  │
│  └────────────────────┬─────────────────────────────────┘  │
│                       │                                     │
│                       ▼ 目标点/路径                          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │          Nav2 导航层 (Navigation Layer)             │  │
│  │  ────────────────────────────────────────────────────│  │
│  │                                                       │  │
│  │  ┌─────────────────┐  ┌─────────────────────────┐   │  │
│  │  │  BT Navigator   │  │  Waypoint Follower      │   │  │
│  │  │  (行为树导航)   │  │  (航点跟随)            │   │  │
│  │  └────────┬────────┘  └───────────┬─────────────┘   │  │
│  │           │                       │                  │  │
│  │           ▼                       ▼                  │  │
│  │  ┌─────────────────────────────────────────────┐    │  │
│  │  │          Planner Server                     │    │  │
│  │  │          (全局路径规划)                    │    │  │
│  │  │  • NavFn Planner                           │    │  │
│  │  │  • Smac Planner 2D                         │    │  │
│  │  └───────────────────┬─────────────────────────┘    │  │
│  │                      │                              │  │
│  │                      ▼ 全局路径                      │  │
│  │  ┌─────────────────────────────────────────────┐    │  │
│  │  │       Controller Server                     │    │  │
│  │  │       (局部路径跟踪与避障)                 │    │  │
│  │  │  • DWB Controller (动态窗口法)             │    │  │
│  │  │  • RPP Controller (纯追踪)                 │    │  │
│  │  └───────────────────┬─────────────────────────┘    │  │
│  │                      │                              │  │
│  │                      ▼ 速度命令                      │  │
│  └──────────────────────┼──────────────────────────────┘  │
│                         │                                  │
│  ┌──────────────────────▼──────────────────────────────┐  │
│  │          Costmap 2D (代价地图层)                   │  │
│  │  ────────────────────────────────────────────────────│  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────┐  │  │
│  │  │ Static Layer │  │ Obstacle Layer│  │ Inflation│  │  │
│  │  │  (静态地图)  │  │  (动态障碍)  │  │  (膨胀)  │  │  │
│  │  └──────────────┘  └──────────────┘  └──────────┘  │  │
│  └──────────────────────┬──────────────────────────────┘  │
│                         │ 传感器数据                       │
│                         ▼                                  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         传感器层 (Sensor Layer)                     │  │
│  │  ────────────────────────────────────────────────────│  │
│  │  ┌────────────┐  ┌────────────┐  ┌──────────────┐  │  │
│  │  │ Lidar      │  │ Ultrasonic │  │ Odometry     │  │  │
│  │  │ 激光雷达   │  │ 超声波     │  │ 里程计       │  │  │
│  │  └────────────┘  └────────────┘  └──────────────┘  │  │
│  └──────────────────────┬──────────────────────────────┘  │
│                         │                                  │
│  ┌──────────────────────▼──────────────────────────────┐  │
│  │          定位层 (Localization Layer)                │  │
│  │  ────────────────────────────────────────────────────│  │
│  │  ┌──────────────────────────────────────────────┐   │  │
│  │  │              AMCL                            │   │  │
│  │  │  (自适应蒙特卡洛定位)                       │   │  │
│  │  │  • 粒子滤波                                  │   │  │
│  │  │  • 地图匹配                                  │   │  │
│  │  │  • TF发布 (map → odom)                      │   │  │
│  │  └──────────────────────────────────────────────┘   │  │
│  └──────────────────────┬──────────────────────────────┘  │
│                         │                                  │
│  ┌──────────────────────▼──────────────────────────────┐  │
│  │          底盘层 (Base Layer)                        │  │
│  │  ────────────────────────────────────────────────────│  │
│  │  ┌──────────────────────────────────────────────┐   │  │
│  │  │       turn_on_wheeltec_robot                 │   │  │
│  │  │  • 电机控制                                  │   │  │
│  │  │  • 里程计发布 (odom → base_footprint)       │   │  │
│  │  │  • cmd_vel 订阅                              │   │  │
│  │  └──────────────────────────────────────────────┘   │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 数据流向

```
用户目标点
    │
    ▼
┌────────────┐
│ BT Navigator│
└──────┬─────┘
       │
       ▼ 请求路径
┌────────────┐
│ Planner    │ ← 读取地图
└──────┬─────┘
       │
       ▼ 全局路径
┌────────────┐
│ Controller │ ← 实时传感器数据 (Lidar + Ultrasonic)
└──────┬─────┘ ← 当前位姿 (AMCL)
       │
       ▼ /cmd_vel
┌────────────┐
│ Base Driver│ → 电机执行
└────────────┘
       │
       ▼ 里程计反馈
┌────────────┐
│   AMCL     │ ← 激光扫描
└──────┬─────┘ ← 地图
       │
       ▼ TF: map → odom
    循环反馈
```

### 2.3 TF坐标变换树

```
        map (世界坐标系)
          │
          │ AMCL发布 (基于粒子滤波估计)
          ▼
    odom_combined (里程计坐标系)
          │
          │ 底盘驱动发布 (基于编码器)
          ▼
    base_footprint (机器人底座投影)
          │
          │ 固定变换
          ▼
      base_link (机器人中心)
       ┌──┴───┬──────────────┬────────────┐
       │      │              │            │
       ▼      ▼              ▼            ▼
   laser_link  ultrasonic_  camera_     imu_link
               front_link   link
```

---

## 3. Launch文件详细分析

### 3.1 主启动文件：`wheeltec_nav2.launch.py`

#### 功能说明

这是导航系统的**主入口文件**，负责启动完整的导航堆栈。

#### 启动流程

```python
def generate_launch_description():
    # 1. 配置参数
    map_file = 'WHEELTEC.yaml'  # 地图文件
    param_file = 'param_senior_diff.yaml'  # 参数文件
    
    # 2. 启动序列
    return LaunchDescription([
        # 2.1 超声波传感器（可选）
        IncludeLaunchDescription('wheeltec_ultrasonic'),
        
        # 2.2 航点循环节点
        Node('nav2_waypoint_cycle'),
        
        # 2.3 底盘控制
        IncludeLaunchDescription('turn_on_wheeltec_robot'),
        
        # 2.4 激光雷达
        IncludeLaunchDescription('wheeltec_lidar'),
        
        # 2.5 Nav2核心
        IncludeLaunchDescription('bringup_launch.py'),
    ])
```

#### 启动参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `map` | WHEELTEC.yaml | 地图文件路径 |
| `params` | param_senior_diff.yaml | 参数文件路径 |
| `use_sim_time` | false | 是否使用仿真时间 |
| `use_ultrasonic` | false | 是否启用超声波 |
| `ultrasonic_serial_port` | /dev/ttyUSB0 | 超声波串口 |

#### 使用示例

```bash
# 基本启动
ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py

# 指定地图
ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py \
  map:=/path/to/mymap.yaml

# 指定机器人型号参数
ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py \
  params:=$(ros2 pkg prefix wheeltec_nav2)/share/wheeltec_nav2/param/wheeltec_params/param_mini_omni.yaml

# 启用超声波避障
ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py \
  use_ultrasonic:=true \
  ultrasonic_serial_port:=/dev/ultrasonic
```

### 3.2 Nav2核心启动：`bringup_launch.py`

#### 功能说明

这是 Nav2 的核心启动文件，负责启动所有导航组件。

#### 启动的核心组件

```yaml
组件列表:
  1. nav2_container: 组件容器（用于组合式启动）
  2. localization_launch: 定位系统（AMCL）
  3. navigation_launch: 导航系统
     - controller_server: 控制器服务器
     - planner_server: 规划器服务器
     - recoveries_server: 恢复行为服务器
     - bt_navigator: 行为树导航器
     - waypoint_follower: 航点跟随器
  4. lifecycle_manager: 生命周期管理器
```

#### 关键参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `slam` | False | 是否启用SLAM（默认使用已知地图） |
| `use_composition` | True | 是否使用组合式启动（提高性能） |
| `autostart` | true | 是否自动启动所有节点 |
| `use_respawn` | False | 节点崩溃是否重启 |

### 3.3 集成超声波：`wheeltec_nav2_with_ultrasonic.launch.py`

#### 功能说明

在标准导航基础上，集成超声波避障传感器。

#### 差异点

```python
# 额外启动超声波传感器
IncludeLaunchDescription(
    'wheeltec_ultrasonic/ultrasonic_sensor.launch.py',
    launch_arguments={
        'use_avoidance': 'true',  # 启用避障
        'serial_port': '/dev/ultrasonic'
    }
)

# 使用集成超声波的参数文件
default_params = 'param_senior_diff_ultrasonic_integrated.yaml'
```

---

## 4. 参数配置系统

### 4.1 参数文件结构

每个参数文件包含以下部分：

```yaml
# 1. AMCL 定位参数
amcl:
  ros__parameters:
    alpha1: 0.4              # 里程计噪声
    max_particles: 2000      # 最大粒子数
    min_particles: 500       # 最小粒子数
    # ... 更多参数

# 2. BT 导航器参数
bt_navigator:
  ros__parameters:
    transform_tolerance: 0.1
    goal_reached_tol: 0.25
    # ... 更多参数

# 3. 控制器参数
controller_server:
  ros__parameters:
    FollowPath:
      plugin: "dwb_core::DWBLocalPlanner"
      # DWB 参数
      # ... 更多参数

# 4. 规划器参数
planner_server:
  ros__parameters:
    GridBased:
      plugin: "nav2_navfn_planner/NavfnPlanner"
      # 规划器参数
      # ... 更多参数

# 5. 代价地图参数
local_costmap:
  ros__parameters:
    width: 3.0               # 局部代价地图宽度
    height: 3.0              # 局部代价地图高度
    # ... 更多参数

global_costmap:
  ros__parameters:
    # 全局代价地图参数
    # ... 更多参数
```

### 4.2 关键参数详解

#### 4.2.1 AMCL 定位参数

```yaml
amcl:
  ros__parameters:
    # 运动模型噪声参数（根据机器人精度调整）
    alpha1: 0.4      # 旋转→旋转噪声（越小越信任里程计旋转）
    alpha2: 0.2      # 平移→旋转噪声
    alpha3: 0.2      # 平移→平移噪声（越小越信任里程计平移）
    alpha4: 0.4      # 旋转→平移噪声
    alpha5: 0.2      # 全向轮额外噪声（仅Omni模型）
    
    # 粒子滤波参数
    max_particles: 2000    # 更多粒子=更精确但更慢
    min_particles: 500     # 最少粒子数
    
    # 激光模型参数
    laser_model_type: "likelihood_field"  # 推荐用于室内
    max_beams: 60          # 使用的激光束数（减少可提速）
    laser_max_range: 100.0 # 激光最大有效距离
    
    # 运动更新阈值
    update_min_d: 0.25     # 平移0.25m后更新
    update_min_a: 0.2      # 旋转0.2rad后更新
    
    # 初始位姿
    set_initial_pose: True
    initial_pose.x: 0.0
    initial_pose.y: 0.0
    initial_pose.yaw: 0.0
    
    # 坐标系
    base_frame_id: "base_footprint"
    odom_frame_id: "odom_combined"
    global_frame_id: "map"
```

#### 4.2.2 DWB 控制器参数

```yaml
controller_server:
  ros__parameters:
    controller_frequency: 20.0  # 控制频率 (Hz)
    
    FollowPath:
      plugin: "dwb_core::DWBLocalPlanner"
      
      # 速度限制
      max_vel_x: 0.5            # 最大前进速度 (m/s)
      min_vel_x: -0.5           # 最大后退速度
      max_vel_y: 0.0            # 侧向速度（差速为0）
      max_vel_theta: 1.0        # 最大旋转速度 (rad/s)
      min_vel_theta: -1.0
      
      # 加速度限制
      acc_lim_x: 2.5            # 线加速度 (m/s²)
      acc_lim_y: 0.0
      acc_lim_theta: 3.2        # 角加速度 (rad/s²)
      decel_lim_x: -2.5         # 线减速度
      decel_lim_theta: -3.2     # 角减速度
      
      # 路径跟踪参数
      path_distance_bias: 32.0  # 路径跟踪权重
      goal_distance_bias: 24.0  # 目标距离权重
      occdist_scale: 0.01       # 避障权重
      
      # 轨迹生成
      vx_samples: 20            # X速度采样数
      vy_samples: 0             # Y速度采样数（差速为0）
      vtheta_samples: 40        # 旋转速度采样数
      sim_time: 1.7             # 轨迹模拟时间 (s)
```

#### 4.2.3 代价地图参数

```yaml
local_costmap:
  ros__parameters:
    # 地图尺寸
    width: 3.0                # 3米×3米
    height: 3.0
    resolution: 0.05          # 5cm分辨率
    
    # 坐标系
    global_frame: odom_combined
    robot_base_frame: base_footprint
    
    # 更新频率
    update_frequency: 5.0     # 代价地图更新频率
    publish_frequency: 2.0    # 发布频率
    
    # 滚动窗口
    rolling_window: true      # 局部地图跟随机器人
    
    # 插件配置
    plugins: ["voxel_layer", "inflation_layer"]
    
    # 膨胀层
    inflation_layer:
      plugin: "nav2_costmap_2d::InflationLayer"
      cost_scaling_factor: 3.0  # 代价衰减因子
      inflation_radius: 0.55    # 膨胀半径（应>机器人半径）
    
    # 体素层（3D障碍物检测）
    voxel_layer:
      plugin: "nav2_costmap_2d::VoxelLayer"
      observation_sources: scan ultrasonic
      
      scan:
        topic: /scan
        max_obstacle_height: 2.0
        clearing: True
        marking: True
      
      ultrasonic:  # 超声波数据源（如果启用）
        topic: /ultrasonic/combined
        max_obstacle_height: 0.5
        clearing: True
        marking: True

global_costmap:
  ros__parameters:
    # 全局地图不滚动
    rolling_window: false
    
    # 插件配置
    plugins: ["static_layer", "obstacle_layer", "inflation_layer"]
    
    # 静态地图层
    static_layer:
      plugin: "nav2_costmap_2d::StaticLayer"
      map_subscribe_transient_local: True
```

### 4.3 不同机器人型号参数

#### 型号对照表

| 参数文件 | 机器人类型 | 说明 |
|----------|------------|------|
| `param_mini_diff.yaml` | 迷你差速 | 小型二轮差速机器人 |
| `param_mini_omni.yaml` | 迷你全向 | 小型三/四全向轮 |
| `param_mini_mec.yaml` | 迷你麦轮 | 小型麦克纳姆轮 |
| `param_senior_diff.yaml` | 高级差速 | 中型差速底盘 ⭐ |
| `param_senior_omni.yaml` | 高级全向 | 中型全向轮底盘 |
| `param_senior_mec.yaml` | 高级麦轮 | 中型麦克纳姆轮 |
| `param_top_4wd.yaml` | 旗舰四驱 | 大型四驱底盘 |
| `param_*_ultrasonic_integrated.yaml` | 集成超声波 | 带超声波避障版本 |

#### 参数差异（以差速为例）

```yaml
# Mini差速 vs Senior差速

# Mini差速（更敏捷，小转弯半径）
max_vel_x: 0.3         # 较慢
max_vel_theta: 0.8     # 较慢旋转
min_turning_radius: 0.0  # 可原地转向

# Senior差速（更稳定，适合载重）
max_vel_x: 0.5         # 较快
max_vel_theta: 1.0     # 较快旋转
min_turning_radius: 0.0  # 可原地转向

# 全向轮（可侧移）
max_vel_x: 0.5
max_vel_y: 0.5         # 启用Y轴速度！
max_vel_theta: 1.0
holonomic_robot: true  # 全向运动！

# 麦克纳姆轮（可斜移）
max_vel_x: 0.5
max_vel_y: 0.5         # 启用Y轴速度！
max_vel_theta: 1.0
holonomic_robot: true
```

---

## 5. Nav2核心组件

### 5.1 组件一览表

| 组件 | 功能 | 插件/算法 |
|------|------|-----------|
| **AMCL** | 定位 | 粒子滤波 |
| **BT Navigator** | 行为树导航 | 行为树 |
| **Planner Server** | 全局路径规划 | NavFn, Smac, Theta* |
| **Controller Server** | 局部控制 | DWB, RPP, TEB |
| **Recoveries Server** | 恢复行为 | Spin, BackUp, Wait |
| **Waypoint Follower** | 航点跟随 | 顺序执行 |
| **Lifecycle Manager** | 生命周期管理 | 节点管理 |
| **Map Server** | 地图服务 | 地图加载 |
| **Costmap 2D** | 代价地图 | 多层融合 |

### 5.2 AMCL（自适应蒙特卡洛定位）

#### 工作原理

```
┌──────────────────────────────────────┐
│         AMCL 定位流程               │
├──────────────────────────────────────┤
│                                      │
│  1. 初始化                           │
│     ├─ 在地图上撒播粒子              │
│     └─ 每个粒子代表一个可能位姿       │
│                                      │
│  2. 预测步骤（运动更新）             │
│     ├─ 读取里程计增量                │
│     ├─ 根据运动模型移动粒子           │
│     └─ 添加噪声（考虑不确定性）       │
│                                      │
│  3. 更新步骤（传感器更新）           │
│     ├─ 获取激光扫描数据              │
│     ├─ 每个粒子计算似然度            │
│     │   (激光数据与地图的匹配程度)    │
│     └─ 更新粒子权重                  │
│                                      │
│  4. 重采样                           │
│     ├─ 根据权重重新分配粒子           │
│     ├─ 高权重粒子复制                │
│     └─ 低权重粒子淘汰                │
│                                      │
│  5. 位姿估计                         │
│     ├─ 计算粒子加权平均              │
│     ├─ 发布 map → odom TF           │
│     └─ 发布位姿协方差                │
│                                      │
└──────────────────────────────────────┘
```

#### 调优技巧

```yaml
# 定位精度 vs 性能权衡

# 高精度配置（慢）
max_particles: 5000
min_particles: 1000
max_beams: 180
update_min_d: 0.1
update_min_a: 0.1

# 平衡配置（推荐）
max_particles: 2000
min_particles: 500
max_beams: 60
update_min_d: 0.25
update_min_a: 0.2

# 高性能配置（快但不太精确）
max_particles: 500
min_particles: 200
max_beams: 30
update_min_d: 0.5
update_min_a: 0.3
```

### 5.3 Planner Server（全局规划器）

#### 支持的规划算法

```yaml
planner_server:
  ros__parameters:
    planner_plugins: ["GridBased"]
    
    GridBased:
      # 选项1: NavFn（Dijkstra/A*）
      plugin: "nav2_navfn_planner/NavfnPlanner"
      use_astar: true  # true=A*, false=Dijkstra
      
      # 选项2: Smac 2D（Hybrid A*）
      # plugin: "nav2_smac_planner/SmacPlanner2D"
      # max_planning_time: 5.0
      
      # 选项3: Theta*（更平滑路径）
      # plugin: "nav2_theta_star_planner/ThetaStarPlanner"
```

#### 路径规划示意图

```
起点 S                                           终点 G
  │                                                │
  │  NavFn路径（沿网格边缘）                      │
  └──┐                                             │
     └──┐   ┌──────────────────────┐              │
        └───┤  障碍物              ├───┐          │
            └──────────────────────┘   └──────────┘
            
  │  Theta*路径（any-angle，更平滑）              │
  └────────┐                                       │
           └──────╲                                │
                   ╲  ┌──────────────────────┐   │
                    ╲─┤  障碍物              │   │
                      └──────────────────────┘╲  │
                                               ╲─┘
```

### 5.4 Controller Server（局部控制器）

#### DWB（Dynamic Window Approach）

```
┌──────────────────────────────────────┐
│      DWB 控制器工作流程             │
├──────────────────────────────────────┤
│                                      │
│  1. 速度空间采样                     │
│     ├─ vx: [-max, max]              │
│     ├─ vy: [-max, max] (全向轮)     │
│     └─ vθ: [-max, max]              │
│                                      │
│  2. 动态窗口约束                     │
│     ├─ 当前速度 ± 加速度×dt         │
│     └─ 过滤不可达速度                │
│                                      │
│  3. 轨迹模拟                         │
│     ├─ 每个速度组合模拟未来轨迹       │
│     ├─ 检查碰撞                      │
│     └─ 计算评分                      │
│                                      │
│  4. 评分函数                         │
│     Score = w1×path_dist            │
│           + w2×goal_dist            │
│           + w3×obstacle_dist        │
│                                      │
│  5. 选择最优轨迹                     │
│     └─ 发布 cmd_vel                 │
│                                      │
└──────────────────────────────────────┘
```

### 5.5 BT Navigator（行为树导航）

#### 默认行为树结构

```xml
<root main_tree_to_execute="MainTree">
  <BehaviorTree ID="MainTree">
    <PipelineSequence name="NavigateWithReplanning">
      
      <!-- 1. 计算路径 -->
      <RateController hz="1.0">
        <ComputePathToPose goal="{goal}"/>
      </RateController>
      
      <!-- 2. 跟随路径 -->
      <FollowPath path="{path}"/>
      
      <!-- 3. 如果失败，执行恢复行为 -->
      <RecoveryNode>
        <Sequence>
          <Spin/>        <!-- 原地旋转 -->
          <Wait/>        <!-- 等待障碍物清除 -->
          <BackUp/>      <!-- 后退 -->
        </Sequence>
      </RecoveryNode>
      
    </PipelineSequence>
  </BehaviorTree>
</root>
```

---

## 6. 地图系统

### 6.1 地图文件格式

#### WHEELTEC.yaml（地图元数据）

```yaml
image: WHEELTEC.pgm      # 地图图像文件
resolution: 0.050000     # 分辨率 (m/pixel)
origin: [-10.0, -10.0, 0.0]  # 地图原点 (x, y, yaw)
negate: 0                # 颜色反转（0=不反转）
occupied_thresh: 0.65    # 占据阈值
free_thresh: 0.196       # 空闲阈值
```

#### WHEELTEC.pgm（地图图像）

```
格式: PGM (Portable Gray Map)
编码: 灰度图像
值含义:
  - 255 (白色): 空闲区域
  - 0 (黑色): 占据区域（障碍物）
  - 127 (灰色): 未知区域
```

### 6.2 地图坐标系

```
┌────────────────────────────────────────┐
│               地图坐标系               │
├────────────────────────────────────────┤
│                                        │
│  Y轴 ↑                                │
│      │                                 │
│      │  (0, 0) = origin[x, y]         │
│      └──────→ X轴                      │
│                                        │
│  机器人初始位姿:                       │
│    initial_pose.x: 0.0                 │
│    initial_pose.y: 0.0                 │
│    initial_pose.yaw: 0.0               │
│                                        │
│  分辨率: 0.05m/pixel                   │
│    1个像素 = 5cm × 5cm                 │
│                                        │
└────────────────────────────────────────┘
```

### 6.3 创建地图

```bash
# 方法1: 使用SLAM建图
ros2 launch wheeltec_robot_slam wheeltec_slam.launch.py

# 遥控机器人探索环境后保存地图
ros2 run nav2_map_server map_saver_cli -f mymap

# 方法2: 使用导航包的保存功能
ros2 launch wheeltec_nav2 save_map.launch.py map_name:=mymap
```

---

## 7. 启动流程

### 7.1 完整启动序列

```bash
# 步骤1: 启动导航系统
ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py

# 系统会自动按以下顺序启动:

[1] 底盘驱动
    ✓ turn_on_wheeltec_robot
    └─ 发布: /odom_combined, /tf (odom→base)

[2] 激光雷达
    ✓ wheeltec_lidar
    └─ 发布: /scan

[3] 超声波（如果启用）
    ✓ wheeltec_ultrasonic
    └─ 发布: /ultrasonic/*

[4] Nav2核心组件
    ✓ map_server (地图服务)
    ✓ amcl (定位)
      └─ 发布: /tf (map→odom)
    ✓ planner_server (规划器)
    ✓ controller_server (控制器)
    ✓ bt_navigator (导航器)
    ✓ waypoint_follower (航点跟随)
    ✓ lifecycle_manager (生命周期管理)

[5] 辅助节点
    ✓ nav2_waypoint_cycle (航点循环)
```

### 7.2 启动检查清单

```bash
# 检查1: 节点启动
ros2 node list
# 应该看到:
# /map_server
# /amcl
# /controller_server
# /planner_server
# /bt_navigator
# ...

# 检查2: TF树完整
ros2 run tf2_tools view_frames
# 应该看到: map → odom_combined → base_footprint → base_link

# 检查3: 激光数据
ros2 topic echo /scan --once

# 检查4: 定位状态
ros2 topic echo /amcl_pose --once

# 检查5: 地图加载
ros2 topic echo /map --once
```

### 7.3 启动问题排查

```bash
# 问题1: TF不完整
# 症状: 缺少 map → odom 变换
# 原因: AMCL未启动或未收到激光数据
# 解决:
ros2 node info /amcl  # 检查AMCL状态
ros2 topic hz /scan   # 确认激光数据频率

# 问题2: 定位不准确
# 症状: 机器人在地图上位置漂移
# 原因: 初始位姿不正确或粒子未收敛
# 解决: 在RViz中使用 "2D Pose Estimate" 重新设置初始位姿

# 问题3: 无法规划路径
# 症状: "Failed to create plan"
# 原因: 目标点在障碍物中或地图外
# 解决: 选择空闲区域作为目标点

# 问题4: 机器人不动
# 症状: 路径规划成功但机器人静止
# 原因: cmd_vel未发布或底盘未响应
# 解决:
ros2 topic echo /cmd_vel  # 检查速度命令
ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.1}}' # 手动测试
```

---

## 8. 支持的机器人型号

### 8.1 差速驱动系列

```
┌──────────────┬─────────────┬───────────────┐
│   型号       │  参数文件   │   特点        │
├──────────────┼─────────────┼───────────────┤
│ Mini差速     │ param_mini_diff.yaml  │ 小巧灵活   │
│ Senior差速   │ param_senior_diff.yaml│ 稳定载重⭐│
│ Top差速      │ param_top_*.yaml      │ 大型平台   │
│ 四轮差速     │ param_four_wheel_diff_*.yaml │ 四驱   │
└──────────────┴─────────────┴───────────────┘

运动特性:
  ✓ 可原地转向
  ✓ 转弯半径小
  ✗ 无侧移能力
  ✗ 无斜向运动

适用场景:
  • 狭窄空间导航
  • 室内配送
  • 巡检巡逻
```

### 8.2 全向轮系列

```
┌──────────────┬─────────────┬───────────────┐
│   型号       │  参数文件   │   特点        │
├──────────────┼─────────────┼───────────────┤
│ Mini全向     │ param_mini_omni.yaml  │ 灵活多向 │
│ Senior全向   │ param_senior_omni.yaml│ 稳定全向 │
│ Top全向      │ param_top_omni.yaml   │ 大型全向 │
└──────────────┴─────────────┴───────────────┘

运动特性:
  ✓ 全方位移动
  ✓ 可原地转向
  ✓ 侧移能力
  ✓ 斜向运动

适用场景:
  • 复杂环境导航
  • 精确对接
  • 仓储物流
```

### 8.3 麦克纳姆轮系列

```
┌──────────────┬─────────────┬───────────────┐
│   型号       │  参数文件   │   特点        │
├──────────────┼─────────────┼───────────────┤
│ Mini麦轮     │ param_mini_mec.yaml   │ 紧凑灵活 │
│ Senior麦轮   │ param_senior_mec_*.yaml│ 载重全向│
│ Top麦轮      │ param_top_mec_*.yaml  │ 重载平台 │
└──────────────┴─────────────┴───────────────┘

运动特性:
  ✓ 全方位移动
  ✓ 可原地转向
  ✓ 侧移能力
  ✓ 斜向运动

适用场景:
  • 狭窄空间操作
  • 精确定位
  • 工业应用
```

### 8.4 选择建议

```
选择决策树:

需要侧移或斜向运动？
  ├─ YES → 全向轮/麦轮
  │        ├─ 预算充足 → 全向轮（更平稳）
  │        └─ 预算有限 → 麦轮（性价比高）
  │
  └─ NO → 差速驱动
           ├─ 小空间 → Mini差速
           ├─ 常规应用 → Senior差速 ⭐推荐
           └─ 重载应用 → Top差速
```

---

## 9. 故障排查指南

### 9.1 常见问题速查表

| 问题 | 可能原因 | 解决方案 |
|------|----------|----------|
| **TF缺失** | AMCL未启动 | 检查AMCL节点和激光数据 |
| **定位漂移** | 里程计不准 | 校准轮径或检查编码器 |
| **无法规划** | 地图问题 | 检查地图文件和目标点 |
| **路径抖动** | 参数不当 | 调整DWB参数 |
| **碰撞障碍** | 膨胀半径小 | 增大inflation_radius |
| **速度过慢** | 限速太低 | 增大max_vel_x |
| **转向困难** | 角速度限制 | 增大max_vel_theta |
| **CPU占用高** | 粒子数过多 | 减少max_particles |

### 9.2 诊断工具

```bash
# 工具1: Nav2诊断脚本
python3 $(ros2 pkg prefix wheeltec_nav2)/share/wheeltec_nav2/scripts/nav_diagnostics.py

# 工具2: TF状态检查
python3 $(ros2 pkg prefix wheeltec_nav2)/share/wheeltec_nav2/scripts/check_tf_status.py

# 工具3: RViz可视化
ros2 launch wheeltec_rviz2 wheeltec_rviz2.launch.py

# 工具4: rqt图形界面
rqt

# 工具5: 话题监控
ros2 topic hz /cmd_vel
ros2 topic hz /scan
ros2 topic hz /odom_combined
```

### 9.3 调试技巧

```bash
# 1. 查看所有Nav2日志
ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py log_level:=debug

# 2. 单独测试AMCL
ros2 run nav2_amcl amcl --ros-args --log-level debug

# 3. 可视化代价地图
# 在RViz中添加 Map 显示，话题选择:
# /local_costmap/costmap
# /global_costmap/costmap

# 4. 监控导航状态
ros2 topic echo /bt_navigator/status

# 5. 手动发送导航目标（测试）
ros2 topic pub /goal_pose geometry_msgs/PoseStamped '{
  header: {frame_id: "map"},
  pose: {
    position: {x: 1.0, y: 1.0, z: 0.0},
    orientation: {x: 0.0, y: 0.0, z: 0.0, w: 1.0}
  }
}'
```

---

## 10. 性能优化建议

### 10.1 计算性能优化

```yaml
# 优化1: 减少粒子数
amcl:
  max_particles: 1000  # 默认2000
  min_particles: 300   # 默认500

# 优化2: 减少激光束数
amcl:
  max_beams: 30  # 默认60

# 优化3: 降低代价地图更新频率
local_costmap:
  update_frequency: 3.0  # 默认5.0
  publish_frequency: 1.0 # 默认2.0

# 优化4: 减少DWB采样数
controller_server:
  FollowPath:
    vx_samples: 10      # 默认20
    vtheta_samples: 20  # 默认40

# 优化5: 使用组合式启动
# bringup_launch.py
use_composition: True  # 减少进程间通信开销
```

### 10.2 导航性能优化

```yaml
# 优化1: 调整速度限制（平衡速度和安全）
controller_server:
  FollowPath:
    max_vel_x: 0.6        # 增加以提速
    max_vel_theta: 1.2    # 增加转向速度

# 优化2: 减小路径跟踪精度（换取速度）
controller_server:
  FollowPath:
    path_distance_bias: 20.0  # 减小（默认32）
    goal_distance_bias: 30.0  # 增大（默认24）

# 优化3: 增大控制器频率
controller_server:
  controller_frequency: 30.0  # 默认20.0

# 优化4: 优化规划器超时
planner_server:
  GridBased:
    max_planning_time: 2.0  # 减小超时时间

# 优化5: 调整目标容忍度
bt_navigator:
  goal_reached_tol: 0.3  # 增大容忍度（默认0.25）
```

### 10.3 稳定性优化

```yaml
# 优化1: 增加变换容忍度
bt_navigator:
  transform_tolerance: 0.2  # 默认0.1

controller_server:
  transform_tolerance: 0.2  # 默认0.1

# 优化2: 启用节点自动重启
# bringup_launch.py
use_respawn: True  # 节点崩溃自动重启

# 优化3: 增大膨胀半径（避免碰撞）
local_costmap:
  inflation_layer:
    inflation_radius: 0.6  # 默认0.55

# 优化4: 调整恢复行为
bt_navigator:
  # 自定义行为树，增加更多恢复策略
```

---

## 11. 实用命令速查

### 11.1 启动命令

```bash
# 基本启动
ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py

# 指定地图
ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py \
  map:=/path/to/map.yaml

# 指定参数文件（切换机器人型号）
ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py \
  params:=$(ros2 pkg prefix wheeltec_nav2)/share/wheeltec_nav2/param/wheeltec_params/param_mini_omni.yaml

# 启用超声波
ros2 launch wheeltec_nav2 wheeltec_nav2_with_ultrasonic.launch.py

# Debug模式
ros2 launch wheeltec_nav2 wheeltec_nav2.launch.py log_level:=debug
```

### 11.2 导航命令

```bash
# 发送导航目标
ros2 topic pub --once /goal_pose geometry_msgs/PoseStamped '{
  header: {frame_id: "map"},
  pose: {position: {x: 2.0, y: 1.0}, orientation: {w: 1.0}}
}'

# 取消导航
ros2 action send_goal /navigate_to_pose \
  nav2_msgs/action/NavigateToPose "{}" --cancel

# 设置初始位姿
ros2 topic pub --once /initialpose geometry_msgs/PoseWithCovarianceStamped '{
  header: {frame_id: "map"},
  pose: {pose: {position: {x: 0.0, y: 0.0}, orientation: {w: 1.0}}}
}'
```

### 11.3 监控命令

```bash
# 查看节点
ros2 node list | grep nav2

# 查看话题
ros2 topic list | grep -E "(cmd_vel|scan|odom|map|amcl)"

# 查看TF树
ros2 run tf2_tools view_frames

# 监控速度命令
ros2 topic echo /cmd_vel

# 监控定位
ros2 topic echo /amcl_pose

# 查看参数
ros2 param list /controller_server
ros2 param get /controller_server FollowPath.max_vel_x
```

---

## 12. 总结

### 12.1 系统特点

✅ **功能完整**：集成AMCL定位、Nav2导航、多传感器融合  
✅ **灵活配置**：支持38种机器人型号参数  
✅ **易于使用**：一键启动，自动初始化  
✅ **高度集成**：底盘、雷达、超声波无缝整合  
✅ **可扩展性**：支持自定义插件和行为树  

### 12.2 适用场景

| 场景 | 推荐配置 |
|------|----------|
| **室内配送** | Senior差速 + AMCL + DWB |
| **仓储物流** | Senior全向/麦轮 + Nav2 |
| **巡检巡逻** | Senior差速 + 航点循环 |
| **商场导览** | Mini全向 + 精确定位 |
| **工业搬运** | Top差速/麦轮 + 重载参数 |

### 12.3 学习路线

```
初学者:
  1. 理解TF坐标系
  2. 掌握AMCL定位原理
  3. 学习基本导航流程
  4. 在RViz中手动导航

进阶:
  1. 调整代价地图参数
  2. 优化控制器参数
  3. 自定义行为树
  4. 编写导航脚本

高级:
  1. 开发自定义插件
  2. 多机器人协同
  3. 动态地图更新
  4. 深度学习集成
```

---

**文档版本**：v1.0  
**最后更新**：2025年10月18日  
**作者**：AI Assistant  

---

*需要更多信息或有疑问，请参考 ROS2 Navigation2 官方文档：https://navigation.ros.org/*


