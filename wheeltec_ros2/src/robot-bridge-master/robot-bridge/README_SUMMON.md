# 🚗 小车召唤功能使用说明

## 📋 功能概述

用户可以通过语音命令"过来"召唤小车，机器人会自动导航到用户位置。

> **🔀 升级版本：** 现已支持**混合定位**（声源+视觉），精度更高！  
> 详见：[README_HYBRID_LOCATOR.md](README_HYBRID_LOCATOR.md)

## 🎯 支持的召唤命令

### 召唤命令
- "过来"
- "过来一下"
- "过来吧"
- "来这儿"
- "来这里"
- "来一下"
- "到这里来"
- "到我这里来"
- "走过来"
- "跟我来"
- "来"
- "来吧"

### 取消命令
- "算了"
- "不用了"
- "停下"
- "取消"
- "别来了"

## 🔧 系统要求

### 硬件要求
- ✅ 麦克风阵列（M260C）- 声源定位
- ✅ 摄像头 - 视觉检测（混合定位模式）
- ✅ 里程计 - 机器人定位
- ✅ Nav2导航系统 - 路径规划

### 软件依赖
- ROS2 Humble
- Nav2
- 讯飞语音识别
- YOLO (ultralytics) - 可选，用于视觉检测
- OpenCV - 可选，用于图像处理

## 🚀 使用方法

### 方法1：语音召唤（推荐）

1. **唤醒机器人**
   ```
   说："小车" 或 其他唤醒词
   ```

2. **发出召唤命令**
   ```
   说："过来一下"
   ```

3. **机器人响应**
   - 播放："我来啦！"
   - 自动导航到你的位置

### 方法2：手动测试

```bash
# 进入测试目录
cd ~/Music/robot-bridge/robot-bridge-master/robot-bridge

# 运行测试脚本
./test_summon.sh
```

选择选项：
- `1` - 查看所有话题
- `2` - 测试DOA角度发布
- `3` - 手动发布召唤命令
- `6` - 完整测试流程

## 📊 工作流程

```
用户说话："过来一下"
    ↓
VAD检测语音活动
    ↓
ASR识别文本 → /voice_words
    ↓
DialogHandler检测到召唤关键词
    ↓
TTS播放："我来啦！"
    ↓
PersonLocator根据DOA角度计算人体位置
    ↓
NavigateHandler发送导航目标
    ↓
Nav2执行路径规划和移动
    ↓
到达目标位置
```

## 🔍 调试方法

### 查看日志

```bash
# 查看主节点日志
ros2 node info /voice_main_node

# 实时查看日志
# （在运行robot-bridge的终端中查看）
```

### 查看话题

```bash
# 查看语音识别结果
ros2 topic echo /voice_words

# 查看DOA角度
ros2 topic echo /awake_angle

# 查看里程计
ros2 topic echo /odom
```

### 手动测试各模块

#### 1. 测试DOA角度
```bash
# 发布角度: 45° (右前方)
ros2 topic pub /awake_angle std_msgs/UInt32 "{data: 45}" --once

# 发布角度: 90° (右侧)
ros2 topic pub /awake_angle std_msgs/UInt32 "{data: 90}" --once

# 发布角度: 270° (左侧)
ros2 topic pub /awake_angle std_msgs/UInt32 "{data: 270}" --once
```

#### 2. 测试召唤命令
```bash
# 发布召唤命令
ros2 topic pub /voice_words std_msgs/String \
  '{data: "{\"msg\":\"过来一下\",\"isFinal\":true,\"robotId\":\"test\"}"}' \
  --once
```

#### 3. 查看导航状态
```bash
# 查看导航action
ros2 action list

# 查看导航action状态
ros2 action info /navigate_to_pose
```

## ⚙️ 配置参数

### 在 person_locator.py 中修改

```python
# 默认距离（人离机器人的估算距离）
self.default_distance = 2.0  # 米

# 坐标系
self.frame_id = 'map'
```

### 在 summon_handler.py 中添加关键词

```python
self.summon_keywords = [
    "过来", "过来一下", "过来吧",
    # 添加更多关键词...
]
```

## 🐛 常见问题

### Q1: 机器人说"我不知道你在哪里"

**原因：**
- 未收到DOA角度
- 里程计数据异常

**解决：**
```bash
# 检查DOA角度话题
ros2 topic echo /awake_angle

# 检查里程计话题
ros2 topic echo /odom
```

### Q2: 机器人不响应召唤命令

**原因：**
- 语音识别失败
- 关键词不匹配

**解决：**
```bash
# 查看语音识别结果
ros2 topic echo /voice_words

# 手动测试命令
ros2 topic pub /voice_words std_msgs/String \
  '{data: "{\"msg\":\"过来\",\"isFinal\":true,\"robotId\":\"test\"}"}' \
  --once
```

### Q3: 机器人导航失败

**原因：**
- Nav2未启动
- 地图未加载
- 目标点不可达

**解决：**
```bash
# 检查Nav2状态
ros2 node list | grep nav

# 检查action服务器
ros2 action list

# 查看导航日志
ros2 topic echo /diagnostics
```

### Q4: DOA角度不准确

**原因：**
- 麦克风阵列未校准
- 环境噪声干扰

**解决：**
- 检查麦克风阵列连接
- 在安静环境测试
- 调整 `default_distance` 参数

## 📈 性能优化

### 1. 调整默认距离

根据实际测试调整人体距离估算：

```python
# person_locator.py
self.default_distance = 1.5  # 如果总是走过头，减小此值
self.default_distance = 2.5  # 如果总是走不到，增大此值
```

### 2. 添加距离估算

基于音量估算距离（高级）：

```python
def estimate_distance(self, volume_db):
    """根据音量估算距离"""
    reference_db = -20
    reference_distance = 1.0
    distance = reference_distance * (10 ** ((reference_db - volume_db) / 20))
    return max(0.5, min(5.0, distance))
```

### 3. 多人场景处理

选择最近的声源：

```python
# 使用音量最大的声源
if len(doa_angles) > 1:
    max_volume_idx = np.argmax(volumes)
    doa_angle = doa_angles[max_volume_idx]
```

## 📝 文件清单

### 新增文件
```
app/voice_node/summon_handler.py       # 召唤命令处理器
app/action_node/person_locator.py      # 人体位置定位
test_summon.sh                         # 测试脚本
README_SUMMON.md                       # 本文档
```

### 修改文件
```
app/voice_node/dialog_handler.py      # 添加召唤命令检测
app/main_node.py                       # 集成召唤功能
```

## 🎉 下一步

### 功能扩展

1. **基于视觉的人体检测**
   - 使用摄像头检测人体
   - 更精确的位置估算

2. **多人识别**
   - 人脸识别
   - 声纹识别

3. **跟随模式**
   - 持续跟随用户
   - 保持固定距离

4. **语音反馈增强**
   - 到达后播放："我到啦！"
   - 无法到达时给出原因

## 📞 技术支持

如有问题，请查看：
- 完整实施方案：`小车召唤功能实施方案.md`
- 项目分析：`robot-bridge项目完整分析.md`

---

**版本：** v1.0  
**更新时间：** 2025年11月  
**状态：** ✅ 已实现（声源定位版本）

