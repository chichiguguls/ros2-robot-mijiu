# Orbbec相机适配更新说明

## 更新内容

### 1. 话题订阅更改
- **原话题**: `/wheeltec/camera/image_raw`
- **新话题**: `/color/image_raw` (Orbbec相机彩色图像)
- **新增话题**: `/color/camera_info` (相机内参信息)

### 2. 新增功能
- 自动获取相机内参信息
- 基于内参自动计算相机FOV
- 使用内参进行更精确的角度和距离计算

### 3. 修改的文件
- `app/action_node/vision_person_detector.py` - 相机订阅和处理
- `检查环境.sh` - 环境检查脚本

### 4. 主要改进

#### 相机内参处理
```python
def camera_info_callback(self, msg):
    """相机内参回调"""
    # 保存相机内参
    self.camera_matrix = np.array(msg.k).reshape(3, 3)
    self.image_width = msg.width
    self.image_height = msg.height
    
    # 根据内参计算水平视场角
    fx = self.camera_matrix[0, 0]  # 焦距
    self.camera_fov = 2 * np.arctan(self.image_width / (2 * fx)) * 180 / np.pi
```

#### 精确角度计算
```python
if self.camera_matrix is not None:
    # 使用相机内参精确计算角度
    fx = self.camera_matrix[0, 0]  # 水平焦距
    angle = np.arctan(center_offset / fx) * 180 / np.pi
else:
    # 使用FOV估算角度（兼容模式）
    angle_per_pixel = self.camera_fov / img_width
    angle = center_offset * angle_per_pixel
```

#### 精确距离估算
```python
if self.camera_matrix is not None:
    # 使用相机内参进行精确计算
    real_person_height = 1.7  # 米
    fy = self.camera_matrix[1, 1]  # 垂直焦距
    distance = (real_person_height * fy) / box_height
```

### 5. 兼容性
- 保持向后兼容，如果没有相机内参则使用原有的估算方法
- 不影响其他模块的功能

### 6. 使用方法
1. 启动Orbbec相机节点：
   ```bash
   ros2 run orbbec_camera orbbec_camera_node --ros-args -p enable_depth:=true -p enable_color:=true
   ```
2. 检查话题是否正常：
   ```bash
   ./检查环境.sh
   ```
3. 确保发布以下话题：
   - `/color/image_raw` (sensor_msgs/Image)
   - `/color/camera_info` (sensor_msgs/CameraInfo)
4. 重启robot-bridge系统

### 7. 预期效果
- 更精确的人体角度检测
- 更准确的距离估算
- 自动适配不同相机的内参
- 提高召唤功能的定位精度
