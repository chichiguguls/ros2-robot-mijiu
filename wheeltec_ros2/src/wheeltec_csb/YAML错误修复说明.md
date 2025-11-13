# YAML配置文件错误修复说明

## ❌ 错误信息

```
[ERROR] Failed to parse global arguments
Couldn't parse params file
Error: Sequence should be of same type. Value type 'integer' do not belong at line_num 21
```

## 🔍 问题原因

ROS2的YAML解析器不支持复杂的列表结构（数组中包含字典）。原配置文件第19-51行的 `sensors:` 列表格式导致解析失败。

## ✅ 已修复

已将传感器配置从YAML文件移除，改为在代码中硬编码（见 `src/e08_ultrasonic_node.cpp` 第58-100行）。

## 🚀 修复步骤

### 1. 重新编译

```bash
cd ~/wheeltec_ros2
colcon build --packages-select wheeltec_csb
source install/setup.bash
```

### 2. 验证配置文件

```bash
# 查看安装后的配置文件
cat install/wheeltec_csb/share/wheeltec_csb/config/e08_ultrasonic_params.yaml

# 确认第19-25行不再有 sensors 列表
```

### 3. 重新启动

```bash
ros2 launch wheeltec_csb csb_ultrasonic.launch.py
```

---

## 📋 修复后的配置文件内容

```yaml
e08_ultrasonic_node:
  ros__parameters:
    # E08一拖四超声波雷达串口配置
    serial_port: "/dev/ultrasonic"
    serial_baudrate: 9600
    
    # 数据格式参数
    data_bits: 8
    stop_bits: 1
    parity: "none"
    
    # 发布频率
    publish_rate: 10.0
    
    # 坐标系
    base_frame: "base_link"
    
    # 传感器基本参数（硬编码3个传感器：前、中、后）
    min_range: 0.02       # 最小量程 2cm
    max_range: 4.0        # 最大量程 4m
    field_of_view: 0.3    # 视场角 约±15度
    
    # 超时设置
    sensor_timeout: 2.0

csb_avoidance_node:
  ros__parameters:
    enable_avoidance: true
    safety_distance: 0.40
    warning_distance: 0.80
    emergency_distance: 0.25
    # ... 其他参数
```

---

## 📍 传感器配置位置

传感器的具体配置（前、中、后的位置、接口等）现在在代码中定义：

**文件**: `src/wheeltec_csb/src/e08_ultrasonic_node.cpp`

**代码位置**: 第58-100行

```cpp
void E08UltrasonicNode::initializeSensors()
{
  // 手动配置3个传感器
  std::vector<std::string> sensor_names = {"front", "middle", "back"};
  std::vector<int> ports = {1, 2, 3};
  
  for (size_t i = 0; i < sensor_names.size(); ++i) {
    std::string name = sensor_names[i];
    int port = ports[i];
    
    SensorConfig config;
    config.name = name;
    config.port = port;
    config.frame_id = "ultrasonic_" + name + "_link";
    
    // 设置默认位置
    if (name == "front") {
      config.x_offset = 0.20;   // 前方: 前0.20m
      config.y_offset = 0.0;
      config.z_offset = 0.05;   // 底部: 高0.05m
      config.yaw_offset = 0.0;  // 朝向: 前
    } else if (name == "middle") {
      config.x_offset = 0.0;    // 中部: 中心
      config.y_offset = 0.0;
      config.z_offset = 0.15;   // 中部: 高0.15m
      config.yaw_offset = 0.0;  // 朝向: 前
    } else if (name == "back") {
      config.x_offset = -0.20;  // 后方: 后0.20m
      config.y_offset = 0.0;
      config.z_offset = 0.05;   // 底部: 高0.05m
      config.yaw_offset = 3.14159; // 朝向: 后(180°)
    }
    
    // 从参数或使用默认值
    config.min_range = 0.02;
    config.max_range = 4.0;
    config.field_of_view = 0.3;
    
    sensors_[port] = config;
  }
}
```

---

## 🔧 如何修改传感器位置

如果需要调整传感器的位置，编辑 `src/e08_ultrasonic_node.cpp`，然后重新编译：

```bash
# 1. 编辑源代码
nano src/wheeltec_csb/src/e08_ultrasonic_node.cpp

# 2. 修改对应位置的 x_offset, y_offset, z_offset

# 3. 重新编译
cd ~/wheeltec_ros2
colcon build --packages-select wheeltec_csb
source install/setup.bash
```

---

## ✅ 验证修复

### 检查1: 编译成功

```bash
cd ~/wheeltec_ros2
colcon build --packages-select wheeltec_csb

# 应该看到:
# Finished <<< wheeltec_csb [XXs]
# Summary: 1 package finished [XXs]
```

### 检查2: 启动成功

```bash
source install/setup.bash
ros2 launch wheeltec_csb csb_ultrasonic.launch.py

# 应该看到:
# [INFO] [e08_ultrasonic_node]: E08超声波传感器节点启动
# [INFO] [e08_ultrasonic_node]: 参数配置:
# [INFO] [e08_ultrasonic_node]:   串口: /dev/ultrasonic
# [INFO] [e08_ultrasonic_node]:   波特率: 9600
```

### 检查3: 有数据输出

```bash
# 新终端
source install/setup.bash
ros2 topic list | grep ultrasonic

# 应该看到:
# /ultrasonic/back
# /ultrasonic/front
# /ultrasonic/middle
```

---

## 📚 相关文档

- `一拖四雷达使用指南.md` - 完整使用说明
- `快速参考.md` - 常用命令
- `START_HERE_一拖四雷达.md` - 快速入门

---

**修复时间**: 2024-10-16  
**问题**: YAML解析错误（复杂列表结构）  
**解决方案**: 移除YAML中的传感器列表，改为代码硬编码

