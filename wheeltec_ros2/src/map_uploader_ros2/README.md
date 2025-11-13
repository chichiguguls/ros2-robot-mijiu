# Map Uploader ROS2

这是一个ROS2包，用于将PGM格式的地图文件和YAML配置文件通过HTTP上传到Java服务器。

## 功能特性

- 直接上传PGM地图文件和YAML配置文件
- 通过HTTP POST请求上传文件到Java服务器
- **自动监控地图文件变化并上传**（保存地图后自动触发）
- 提供手动触发上传的服务
- 发布上传状态消息
- 可选的PNG转换功能（默认关闭）
- **支持配置文件方式配置服务器IP和机器人ID**（新功能）

## 安装依赖

在运行此包之前，请确保安装以下Python依赖：

```bash
# 必需依赖
pip3 install requests watchdog pyyaml

# 可选依赖（用于完整版本的图像处理）
pip3 install pillow

# 或者安装ImageMagick（用于简化版本的图像转换）
sudo apt-get install imagemagick
```

## 版本说明

本包提供两个版本的节点：

1. **完整版本** (`map_uploader_node`): 直接上传PGM和YAML文件，自动监控文件变化
2. **简化版本** (`simple_map_uploader_node`): 支持可选的PNG转换功能，自动监控文件变化

## 编译包

```bash
cd ~/wheeltec_ros2
colcon build --packages-select map_uploader_ros2
source install/setup.bash
```

## 配置方法

### 使用配置文件（推荐）

节点会自动查找配置文件 `config/upload_config.yaml`，你可以直接编辑此文件来配置服务器和机器人信息：

```bash
# 编辑配置文件
nano ~/wheeltec_ros2/src/map_uploader_ros2/config/upload_config.yaml
```

配置文件内容示例：

```yaml
# 地图上传配置文件
# 每个机器人可以修改此文件来配置自己的参数

# 服务器配置
server:
  ip: "175.27.224.36"      # 修改为你的服务器IP
  port: 8877
  api_path: "/rob/robController/convertPgmToPng"

# 机器人ID配置
robot:
  id: "1942761151209279488"  # 修改此处为当前机器人的ID（支持长数字格式）

# 地图文件路径配置
map:
  pgm_path: "/home/wheeltec/wheeltec_ros2/src/wheeltec_robot_nav2/map/WHEELTEC.pgm"
  yaml_path: "/home/wheeltec/wheeltec_ros2/src/wheeltec_robot_nav2/map/WHEELTEC.yaml"

# 上传选项
upload:
  interval: 30.0           # 上传间隔时间（秒）
  convert_to_png: false    # 是否转换为PNG格式
```

**重要说明：**
- 每个机器人只需要修改配置文件中的 `robot.id` 字段
- 服务器IP已经默认设置为 `175.27.224.36`
- 机器人ID支持长数字格式（如：`"1942761151209279488"`）
- 修改配置文件后需要重新编译包：`colcon build --packages-select map_uploader_ros2`

## 使用方法

### 1. 启动完整版本节点

```bash
# 使用配置文件（推荐，节点会自动加载config/upload_config.yaml）
ros2 launch map_uploader_ros2 map_uploader.launch.py

# 或者使用自定义参数（会覆盖配置文件）
ros2 launch map_uploader_ros2 map_uploader.launch.py \
    server_url:=http://175.27.224.36:8877/rob/robController/convertPgmToPng \
    robot_no:=29 \
    map_file_path:=/home/wheeltec/wheeltec_ros2/src/wheeltec_robot_nav2/map/WHEELTEC.pgm \
    yaml_file_path:=/home/wheeltec/wheeltec_ros2/src/wheeltec_robot_nav2/map/WHEELTEC.yaml \
    upload_interval:=60.0

# 指定自定义配置文件路径
ros2 launch map_uploader_ros2 map_uploader.launch.py \
    config_file:=/path/to/your/upload_config.yaml
```

### 2. 启动简化版本节点（推荐）

```bash
# 使用配置文件（推荐，节点会自动加载config/upload_config.yaml）
ros2 launch map_uploader_ros2 simple_map_uploader.launch.py

# 或者使用自定义参数（会覆盖配置文件）
ros2 launch map_uploader_ros2 simple_map_uploader.launch.py \
    server_url:=http://175.27.224.36:8877/rob/robController/convertPgmToPng \
    robot_no:=29 \
    map_file_path:=/home/wheeltec/wheeltec_ros2/src/wheeltec_robot_nav2/map/WHEELTEC.pgm \
    yaml_file_path:=/home/wheeltec/wheeltec_ros2/src/wheeltec_robot_nav2/map/WHEELTEC.yaml \
    upload_interval:=60.0 \
    convert_to_png:=false

# 指定自定义配置文件路径
ros2 launch map_uploader_ros2 simple_map_uploader.launch.py \
    config_file:=/path/to/your/upload_config.yaml
```

### 3. 直接启动节点

```bash
# 启动简化版本节点
ros2 run map_uploader_ros2 simple_map_uploader_node

# 启动完整版本节点
ros2 run map_uploader_ros2 map_uploader_node
```

### 4. 测试上传功能

```bash
# 运行测试脚本
cd ~/wheeltec_ros2/src/map_uploader_ros2
python3 scripts/test_upload.py

# 使用自定义参数测试单文件
python3 scripts/test_upload.py http://192.168.1.7:8877/rob/robController/convertPgmToPng 29 /path/to/map.pgm

# 测试多文件上传（推荐）
python3 scripts/test_multi_upload.py

# 使用自定义参数测试多文件上传
python3 scripts/test_multi_upload.py http://192.168.1.7:8877/rob/robController/convertPgmToPng 29 /path/to/map.pgm /path/to/map.yaml
```

### 5. 手动触发上传

```bash
ros2 service call /upload_map std_srvs/srv/Trigger
```

### 6. 查看上传状态

```bash
ros2 topic echo /map_upload_status
```

## 参数说明

### 配置文件参数

- `server.ip`: 服务器IP地址（默认: 175.27.224.36）
- `server.port`: 服务器端口（默认: 8877）
- `server.api_path`: API路径（默认: /rob/robController/convertPgmToPng）
- `robot.id`: 机器人ID，会作为robotNo参数传递给服务器
- `map.pgm_path`: PGM地图文件的完整路径
- `map.yaml_path`: YAML地图配置文件的完整路径
- `upload.interval`: 定时上传的间隔时间（秒）
- `upload.convert_to_png`: 是否将PGM转换为PNG格式（仅简化版）

### ROS2启动参数

- `config_file`: 配置文件路径（可选，如不指定则自动查找）
- `server_url`: Java服务器的URL地址（会覆盖配置文件）
- `robot_no`: 机器人ID（会覆盖配置文件）
- `map_file_path`: PGM地图文件的完整路径（会覆盖配置文件）
- `yaml_file_path`: YAML地图配置文件的完整路径（会覆盖配置文件）
- `upload_interval`: 定时上传的间隔时间（秒，会覆盖配置文件）
- `convert_to_png`: 是否将PGM转换为PNG格式（仅简化版，会覆盖配置文件）

## 服务和话题

### 服务
- `/upload_map` (std_srvs/srv/Trigger): 手动触发地图上传

### 话题
- `/map_upload_status` (std_msgs/msg/String): 发布上传状态消息

## 上传数据格式

节点会通过HTTP POST请求同时上传以下数据：

**Form-data参数：**
- `robotNo`: 机器人ID（字符串）
- `file`: 主地图文件（PGM格式）
- `pgmFile`: PGM地图文件
- `yamlFile`: YAML配置文件

## 注意事项

1. 确保指定的PGM和YAML地图文件都存在且可读
2. 确保网络连接正常，能够访问Java服务器
3. 服务器响应码为200时表示上传成功
4. 临时PNG文件会在上传后自动清理
5. 同时上传PGM和YAML文件，确保地图数据完整

## 故障排除

如果遇到问题，请检查：

1. PGM和YAML地图文件路径是否正确
2. 网络连接是否正常
3. 服务器URL是否可访问
4. Python依赖是否正确安装
5. 查看节点日志获取详细错误信息

## 更新说明

**v3.0.0 配置文件支持更新：**
- 🎉 **新增配置文件支持**（推荐使用）
- 🎉 **服务器IP已更新为 175.27.224.36**
- 🎉 **支持从YAML配置文件读取所有参数**
- 🎉 **每个机器人只需修改robot.id即可**
- ✅ 自动查找配置文件，无需手动指定路径
- ✅ 配置文件参数优先，可被启动参数覆盖

**v2.0.0 重大更新：**
- ✅ 支持同时上传PGM和YAML文件
- ✅ 新增 `pgmFile` 和 `yamlFile` form-data参数
- ✅ 新增多文件上传测试脚本
- ✅ 完善错误处理和日志记录
- ✅ 默认直接上传PGM文件，无需PNG转换
- ✅ 可选的PNG转换功能（通过参数控制）
- 🚀 **新增自动文件监控功能**（保存地图后自动上传）
- 🚀 **移除定时上传功能**，改为事件驱动
- 🚀 **保留手动上传服务**，支持按需上传

## 快速开始（针对不同机器人）

1. 编辑配置文件设置机器人ID：
```bash
nano ~/wheeltec_ros2/src/map_uploader_ros2/config/upload_config.yaml
# 修改 robot.id 为你的机器人ID（如 "1", "2", "3" 等）
```

2. 编译包：
```bash
cd ~/wheeltec_ros2
colcon build --packages-select map_uploader_ros2
source install/setup.bash
```

3. 启动节点：
```bash
ros2 launch map_uploader_ros2 simple_map_uploader.launch.py
```

完成！节点会自动使用配置文件中的设置，并在地图文件变化时自动上传到服务器 175.27.224.36。
