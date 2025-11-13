# ✅ 小车召唤功能实施检查清单

## 📦 1. 代码文件检查

### 新增文件
- [x] `app/voice_node/summon_handler.py` - 召唤命令处理器
- [x] `app/action_node/person_locator.py` - 人体位置定位
- [x] `test_summon.sh` - 测试脚本
- [x] `README_SUMMON.md` - 使用说明
- [x] `SUMMON_CHECKLIST.md` - 本检查清单

### 修改文件
- [x] `app/voice_node/dialog_handler.py` - 添加召唤检测
- [x] `app/main_node.py` - 集成召唤功能

## 🔧 2. 环境配置

### Python依赖
```bash
# 基础依赖（应该已安装）
- [ ] requests
- [ ] websocket-client
- [ ] pyaudio
- [ ] sounddevice
- [ ] webrtcvad

# 如需视觉检测（可选）
- [ ] ultralytics (YOLO)
- [ ] opencv-python
```

安装命令：
```bash
pip3 install requests websocket-client pyaudio sounddevice webrtcvad
```

### ROS2依赖
- [x] rclpy
- [x] std_msgs
- [x] geometry_msgs
- [x] nav_msgs
- [x] nav2_msgs

## 🎯 3. 硬件检查

### 麦克风阵列（M260C）
- [ ] 硬件已连接：`/dev/ttyCH343USB0`
- [ ] 串口权限配置：`sudo chmod 666 /dev/ttyCH343USB0`
- [ ] DOA角度话题可用：`ros2 topic list | grep awake_angle`

检查命令：
```bash
# 查看串口设备
ls -l /dev/ttyCH343USB0

# 测试串口
sudo cat /dev/ttyCH343USB0
```

### 里程计
- [ ] 里程计话题可用：`ros2 topic echo /odom`
- [ ] 里程计数据正常

检查命令：
```bash
# 查看里程计
ros2 topic echo /odom --once
```

### 导航系统
- [ ] Nav2已启动
- [ ] 地图已加载
- [ ] NavigateToPose action可用

检查命令：
```bash
# 查看action列表
ros2 action list

# 查看导航action
ros2 action info /navigate_to_pose
```

## 🧪 4. 功能测试

### 测试1：DOA角度发布
```bash
# 手动发布DOA角度
ros2 topic pub /awake_angle std_msgs/UInt32 "{data: 90}" --once

# 查看日志，应该看到：
# [voice_main_node]: 收到DOA角度: 90°
```
- [ ] DOA角度能正常接收
- [ ] 日志显示正确

### 测试2：召唤命令识别
```bash
# 手动发布召唤命令
ros2 topic pub /voice_words std_msgs/String \
  '{data: "{\"msg\":\"过来一下\",\"isFinal\":true,\"robotId\":\"test\"}"}' \
  --once

# 应该看到：
# [voice_main_node]: 🎯 检测到召唤命令: "过来一下"
# [voice_main_node]: 🚗 触发召唤模式
```
- [ ] 召唤命令能被识别
- [ ] TTS播放"我来啦！"

### 测试3：人体位置计算
```bash
# 先发布DOA角度
ros2 topic pub /awake_angle std_msgs/UInt32 "{data: 45}" --once

# 再发布召唤命令
ros2 topic pub /voice_words std_msgs/String \
  '{data: "{\"msg\":\"过来\",\"isFinal\":true,\"robotId\":\"test\"}"}' \
  --once

# 应该看到：
# [voice_main_node]: 📍 估算人体位置: x=X.XX, y=Y.YY, 基于DOA角度=45°
```
- [ ] 位置计算正确
- [ ] 日志显示坐标

### 测试4：导航触发
```bash
# 完整流程测试
# 1. 确保机器人在已知位置
# 2. 发布DOA角度
ros2 topic pub /awake_angle std_msgs/UInt32 "{data: 90}" --once

# 3. 发布召唤命令
ros2 topic pub /voice_words std_msgs/String \
  '{data: "{\"msg\":\"过来\",\"isFinal\":true,\"robotId\":\"test\"}"}' \
  --once

# 4. 观察机器人是否开始移动
```
- [ ] 导航命令发送成功
- [ ] 机器人开始移动
- [ ] 机器人朝向正确方向

### 测试5：语音召唤（真实场景）
```bash
# 1. 启动robot-bridge
python3 app/main.py

# 2. 唤醒机器人
说："小车"

# 3. 发出召唤命令
说："过来一下"

# 4. 观察机器人反应
```
- [ ] 唤醒成功
- [ ] 召唤命令识别
- [ ] 播放确认语音
- [ ] 机器人移动到位

## 🔍 5. 调试检查

### 日志检查
```bash
# 启动时应该看到：
# [voice_main_node]: 👤 人体位置定位处理器已初始化（声源定位模式）
# [voice_main_node]: MainNode initialized...
```
- [ ] 初始化日志正常
- [ ] 无错误信息

### 话题检查
```bash
# 查看所有话题
ros2 topic list

# 应该包含：
# /voice_words
# /awake_angle
# /odom
# /robot_speak
```
- [ ] 所有必要话题存在
- [ ] 话题类型正确

### 节点检查
```bash
# 查看节点信息
ros2 node info /voice_main_node

# 应该包含订阅：
# /voice_words
# /awake_angle
# /odom
# /tts_done
```
- [ ] 节点正常运行
- [ ] 订阅关系正确

## 🐛 6. 常见问题排查

### 问题1: 找不到模块
```
ModuleNotFoundError: No module named 'voice_node.summon_handler'
```
**解决：**
- [ ] 检查文件路径是否正确
- [ ] 检查文件名是否正确
- [ ] 重新source环境：`source bridge-venv/bin/activate`

### 问题2: 无法读取串口
```
Failed to open serial: [Errno 13] Permission denied: '/dev/ttyCH343USB0'
```
**解决：**
```bash
sudo chmod 666 /dev/ttyCH343USB0
# 或
sudo usermod -a -G dialout $USER
```
- [ ] 串口权限已配置

### 问题3: 导航失败
```
Action server not available!
```
**解决：**
```bash
# 检查Nav2是否启动
ros2 node list | grep nav

# 重启Nav2
ros2 launch wheeltec_robot_nav2 nav2.launch.py
```
- [ ] Nav2已正确启动

### 问题4: 里程计数据异常
```
❌ 无法获取机器人当前位置
```
**解决：**
```bash
# 检查里程计话题
ros2 topic echo /odom --once

# 检查底盘驱动
ros2 node list | grep wheeltec
```
- [ ] 里程计正常工作

## 📊 7. 性能测试

### 响应时间
- [ ] 语音识别 < 2秒
- [ ] 位置计算 < 0.5秒
- [ ] 导航触发 < 1秒
- [ ] 总响应时间 < 3秒

### 定位精度
- [ ] 角度误差 < ±10°
- [ ] 距离误差 < ±0.5米
- [ ] 到达目标位置 < ±0.5米

### 可靠性
- [ ] 连续召唤10次，成功率 > 80%
- [ ] 不同方向召唤，都能正确响应
- [ ] 障碍物检测正常工作

## 🚀 8. 部署准备

### 启动脚本
- [x] 测试脚本已创建：`test_summon.sh`
- [ ] 添加执行权限：`chmod +x test_summon.sh`

### 文档
- [x] 使用说明：`README_SUMMON.md`
- [x] 实施方案：`小车召唤功能实施方案.md`
- [x] 检查清单：`SUMMON_CHECKLIST.md`

### 备份
- [ ] 备份原始文件
- [ ] 提交到版本控制

## ✅ 9. 最终验证

### 完整流程测试
1. [ ] 启动robot-bridge主程序
2. [ ] 说"小车"唤醒
3. [ ] 说"过来一下"召唤
4. [ ] 机器人播放"我来啦！"
5. [ ] 机器人导航到用户位置
6. [ ] 到达后停止

### 边界测试
- [ ] 距离很近（< 1米）
- [ ] 距离较远（> 3米）
- [ ] 在机器人左侧召唤
- [ ] 在机器人右侧召唤
- [ ] 在机器人后方召唤
- [ ] 有障碍物阻挡时

### 异常处理
- [ ] 无DOA角度数据时
- [ ] 无里程计数据时
- [ ] 导航失败时
- [ ] 目标不可达时

## 🎉 10. 完成标记

当所有上述项目都完成后：

- [ ] **核心功能已实现**
- [ ] **所有测试通过**
- [ ] **文档已完善**
- [ ] **性能符合要求**
- [ ] **可以投入使用**

---

**完成日期：** ___________  
**测试人员：** ___________  
**备注：** ___________

---

## 📞 支持

如有问题，请参考：
- `README_SUMMON.md` - 使用说明
- `小车召唤功能实施方案.md` - 完整方案
- 项目日志文件

**祝部署顺利！** 🚀



