# 地图上传器快速开始

## 🚀 三步配置，立即使用

### 第1步：编辑配置文件
```bash
nano ~/wheeltec_ros2/src/map_uploader_ros2/config/upload_config.yaml
```

### 第2步：修改机器人ID
找到这一行并修改：
```yaml
robot:
  id: "1942761151209279488"  # ⬅️ 改成你的机器人ID（支持长数字格式）
```

### 第3步：编译并启动
```bash
cd ~/wheeltec_ros2
colcon build --packages-select map_uploader_ros2
source install/setup.bash
ros2 launch map_uploader_ros2 simple_map_uploader.launch.py
```

## ✅ 完成！

节点会自动：
- 📡 连接到服务器 **175.27.224.36:8877**
- 🤖 使用你设置的机器人ID
- 📤 在地图保存时自动上传
- 📊 发布上传状态消息

## 📝 配置文件说明

```yaml
# 服务器配置（已配置好，无需修改）
server:
  ip: "175.27.224.36"
  port: 8877
  api_path: "/rob/robController/convertPgmToPng"

# 机器人ID（必须修改为你的机器人ID）
robot:
  id: "1942761151209279488"  # ⬅️ 在这里改（支持长数字格式）

# 地图路径（默认即可）
map:
  pgm_path: "/home/wheeltec/wheeltec_ros2/src/wheeltec_robot_nav2/map/WHEELTEC.pgm"
  yaml_path: "/home/wheeltec/wheeltec_ros2/src/wheeltec_robot_nav2/map/WHEELTEC.yaml"

# 上传选项（默认即可）
upload:
  interval: 30.0
  convert_to_png: false
```

## 🔍 验证配置

启动后查看日志，确认显示正确：

```
[INFO] [simple_map_uploader_node]: 成功加载配置文件
[INFO] [simple_map_uploader_node]: 服务器URL: http://175.27.224.36:8877/...
[INFO] [simple_map_uploader_node]: 机器人ID: 1942761151209279488  ⬅️ 确认这里
```

## 🛠️ 常用命令

### 手动触发上传
```bash
ros2 service call /upload_map std_srvs/srv/Trigger
```

### 查看上传状态
```bash
ros2 topic echo /map_upload_status
```

### 快速编辑配置
```bash
cd ~/wheeltec_ros2/src/map_uploader_ros2
./scripts/edit_config.sh
```

## 💡 提示

- ✨ 只需修改 `robot.id` 一个参数
- 🔄 修改后需要重新编译
- 📡 确保网络能访问服务器
- 🗺️ 地图保存后会自动上传

## 📚 更多文档

- 完整文档：[README.md](README.md)
- 配置说明：[配置说明.md](配置说明.md)
- 更新说明：[更新说明-配置文件支持.md](更新说明-配置文件支持.md)

