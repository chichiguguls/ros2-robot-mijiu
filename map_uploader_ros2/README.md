# Map Uploader ROS2

这是一个ROS2包，用于将PGM格式的地图文件和YAML配置文件通过HTTP上传到Java服务器。

## 功能特性

- 直接上传PGM地图文件和YAML配置文件
- 通过HTTP POST请求上传文件到Java服务器
- 支持定时自动上传
- 提供手动触发上传的服务
- 发布上传状态消息
- 可选的PNG转换功能（默认关闭）

## 安装依赖

在运行此包之前，请确保安装以下Python依赖：

```bash
# 必需依赖
pip3 install requests

# 可选依赖（用于完整版本的图像处理）
pip3 install pillow

# 或者安装ImageMagick（用于简化版本的图像转换）
sudo apt-get install imagemagick
```

## 版本说明

本包提供两个版本的节点：

1. **完整版本** (`map_uploader_node`): 直接上传PGM和YAML文件，无需转换
2. **简化版本** (`simple_map_uploader_node`): 支持可选的PNG转换功能（默认关闭）

## 编译包

```bash
cd ~/wheeltec_ros2
colcon build --packages-select map_uploader_ros2
source install/setup.bash
```

## 使用方法

### 1. 启动完整版本节点

```bash
# 使用默认参数
ros2 launch map_uploader_ros2 map_uploader.launch.py

# 使用自定义参数
ros2 launch map_uploader_ros2 map_uploader.launch.py \
    server_url:=http://192.168.1.7:8877/rob/robController/convertPgmToPng \
    robot_no:=29 \
    map_file_path:=/home/wheeltec/wheeltec_ros2/src/wheeltec_robot_nav2/map/WHEELTEC.pgm \
    yaml_file_path:=/home/wheeltec/wheeltec_ros2/src/wheeltec_robot_nav2/map/WHEELTEC.yaml \
    upload_interval:=60.0
```

### 2. 启动简化版本节点（推荐）

```bash
# 使用默认参数
ros2 launch map_uploader_ros2 simple_map_uploader.launch.py

# 使用自定义参数
ros2 launch map_uploader_ros2 simple_map_uploader.launch.py \
    server_url:=http://192.168.1.7:8877/rob/robController/convertPgmToPng \
    robot_no:=29 \
    map_file_path:=/home/wheeltec/wheeltec_ros2/src/wheeltec_robot_nav2/map/WHEELTEC.pgm \
    yaml_file_path:=/home/wheeltec/wheeltec_ros2/src/wheeltec_robot_nav2/map/WHEELTEC.yaml \
    upload_interval:=60.0 \
    convert_to_png:=false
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

- `server_url`: Java服务器的URL地址
- `robot_no`: 机器人ID，会作为robotNo参数传递给服务器
- `map_file_path`: PGM地图文件的完整路径
- `yaml_file_path`: YAML地图配置文件的完整路径
- `upload_interval`: 定时上传的间隔时间（秒）
- `convert_to_png`: 是否将PGM转换为PNG格式（仅简化版）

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

**v1.2.0 更新功能：**
- ✅ 支持同时上传PGM和YAML文件
- ✅ 新增 `pgmFile` 和 `yamlFile` form-data参数
- ✅ 新增多文件上传测试脚本
- ✅ 完善错误处理和日志记录
- ✅ 默认直接上传PGM文件，无需PNG转换
- ✅ 可选的PNG转换功能（通过参数控制）
