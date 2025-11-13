#include "wheeltec_csb/e08_ultrasonic_node.hpp"
#include <cstring>
#include <thread>
#include <chrono>

namespace wheeltec_csb
{

E08UltrasonicNode::E08UltrasonicNode()
: Node("e08_ultrasonic_node"),
  serial_initialized_(false)
{
  RCLCPP_INFO(this->get_logger(), "E08超声波传感器节点启动");
  
  initializeParameters();
  initializeSensors();
  initializeSerial();
  publishStaticTransforms();
  
  // 创建定时器
  auto timer_period = std::chrono::duration<double>(1.0 / publish_rate_);
  timer_ = this->create_wall_timer(
    timer_period,
    std::bind(&E08UltrasonicNode::timerCallback, this));
  
  last_serial_read_ = this->now();
  
  RCLCPP_INFO(this->get_logger(), "E08节点初始化完成");
}

E08UltrasonicNode::~E08UltrasonicNode()
{
  if (serial_port_ && serial_port_->isOpen()) {
    serial_port_->close();
    RCLCPP_INFO(this->get_logger(), "串口已关闭");
  }
}

void E08UltrasonicNode::initializeParameters()
{
  // 声明并获取参数
  this->declare_parameter("serial_port", "/dev/ultrasonic");
  this->declare_parameter("serial_baudrate", 9600);
  this->declare_parameter("base_frame", "base_link");
  this->declare_parameter("publish_rate", 10.0);
  this->declare_parameter("sensor_timeout", 2.0);
  
  serial_port_name_ = this->get_parameter("serial_port").as_string();
  serial_baudrate_ = this->get_parameter("serial_baudrate").as_int();
  base_frame_ = this->get_parameter("base_frame").as_string();
  publish_rate_ = this->get_parameter("publish_rate").as_double();
  sensor_timeout_ = this->get_parameter("sensor_timeout").as_double();
  
  RCLCPP_INFO(this->get_logger(), "参数配置:");
  RCLCPP_INFO(this->get_logger(), "  串口: %s", serial_port_name_.c_str());
  RCLCPP_INFO(this->get_logger(), "  波特率: %d", serial_baudrate_);
  RCLCPP_INFO(this->get_logger(), "  发布频率: %.1f Hz", publish_rate_);
}

void E08UltrasonicNode::initializeSensors()
{
  // 从参数服务器加载传感器配置
  this->declare_parameter("sensors", std::vector<std::string>());
  
  // 手动配置3个传感器：前方、中部和后方
  std::vector<std::string> sensor_names = {"front", "middle", "back"};
  std::vector<int> ports = {1, 2, 3};  // 接口1=前方, 接口2=中部, 接口3=后方
  
  for (size_t i = 0; i < sensor_names.size(); ++i) {
    std::string name = sensor_names[i];
    int port = ports[i];
    
    SensorConfig config;
    config.name = name;
    config.port = port;
    config.frame_id = "ultrasonic_" + name + "_link";
    
    // 设置实际传感器位置（基于机器人实测坐标）
    // 坐标系：base_link（机器人中心），X前Y左Z上
    if (name == "front") {
      config.x_offset = 0.0;      // X: 前后位置（米）
      config.y_offset = 0.15;     // Y: 左右位置（米，正值=左侧）
      config.z_offset = 0.31;     // Z: 高度（米）
      config.yaw_offset = 0.0;    // Yaw: 朝向（弧度，0=正前方）
    } else if (name == "middle") {
      config.x_offset = 0.0;      // X: 前后位置
      config.y_offset = 0.13;     // Y: 左右位置
      config.z_offset = 0.91;     // Z: 高度（较高位置）
      config.yaw_offset = 0.0;    // Yaw: 朝向正前方
    } else if (name == "back") {
      config.x_offset = 0.0;      // X: 前后位置
      config.y_offset = -0.10;    // Y: 左右位置（负值=右侧）
      config.z_offset = 0.50;     // Z: 高度
      config.yaw_offset = 3.14159;// Yaw: 朝向正后方（180°）
    }
    
    config.min_range = 0.02;
    config.max_range = 4.0;
    config.field_of_view = 0.3;
    
    sensors_[port] = config;
    current_distances_[port] = 0.0;
    last_data_time_[port] = this->now();
    
    // 创建发布器
    std::string topic = "ultrasonic/" + name;
    range_publishers_[port] = this->create_publisher<sensor_msgs::msg::Range>(topic, 10);
    
    RCLCPP_INFO(this->get_logger(), "配置传感器: %s (接口%d)", name.c_str(), port);
  }
  
  // 创建TF广播器
  static_tf_broadcaster_ = std::make_shared<tf2_ros::StaticTransformBroadcaster>(this);
}

void E08UltrasonicNode::initializeSerial()
{
  try {
    serial_port_ = std::make_unique<serial::Serial>(
      serial_port_name_,
      serial_baudrate_,
      serial::Timeout::simpleTimeout(100)
    );
    
    if (serial_port_->isOpen()) {
      serial_initialized_ = true;
      RCLCPP_INFO(this->get_logger(), "✅ 串口打开成功: %s @ %d bps", 
                  serial_port_name_.c_str(), serial_baudrate_);
    } else {
      RCLCPP_ERROR(this->get_logger(), "❌ 串口打开失败: %s", serial_port_name_.c_str());
    }
  } catch (const std::exception& e) {
    RCLCPP_ERROR(this->get_logger(), "❌ 串口初始化异常: %s", e.what());
    serial_initialized_ = false;
  }
}

void E08UltrasonicNode::publishStaticTransforms()
{
  std::vector<geometry_msgs::msg::TransformStamped> transforms;
  
  for (const auto& [port, config] : sensors_) {
    geometry_msgs::msg::TransformStamped transform;
    
    transform.header.stamp = this->now();
    transform.header.frame_id = base_frame_;
    transform.child_frame_id = config.frame_id;
    
    transform.transform.translation.x = config.x_offset;
    transform.transform.translation.y = config.y_offset;
    transform.transform.translation.z = config.z_offset;
    
    tf2::Quaternion quat;
    quat.setRPY(0, 0, config.yaw_offset);
    transform.transform.rotation.x = quat.x();
    transform.transform.rotation.y = quat.y();
    transform.transform.rotation.z = quat.z();
    transform.transform.rotation.w = quat.w();
    
    transforms.push_back(transform);
  }
  
  static_tf_broadcaster_->sendTransform(transforms);
  RCLCPP_INFO(this->get_logger(), "✅ 发布了 %zu 个静态TF变换", transforms.size());
}

void E08UltrasonicNode::timerCallback()
{
  if (!serial_initialized_ || !serial_port_ || !serial_port_->isOpen()) {
    return;
  }
  
  // 清空输入缓冲区(避免旧数据干扰) - 只清空输入,不清空输出
  try {
    serial_port_->flushInput();
  } catch (...) {
    // 如果flushInput不可用,使用read清空
    if (serial_port_->available() > 0) {
      serial_port_->read(serial_port_->available());
    }
  }
  
  // E08 受控输出模式：先发送触发指令
  sendTriggerCommand();
  
  // 等待 E08 响应（增加到200ms，确保DYP-A21传感器完成超声波测量）
  std::this_thread::sleep_for(std::chrono::milliseconds(200));
  
  // 读取数据
  readSerialData();
}

void E08UltrasonicNode::readSerialData()
{
  try {
    size_t available = serial_port_->available();
    if (available > 0) {
      std::vector<uint8_t> temp_buffer(available);
      size_t bytes_read = serial_port_->read(temp_buffer.data(), available);
      
      // 调试：打印接收到的原始数据
      RCLCPP_DEBUG(this->get_logger(), "接收 %zu 字节数据", bytes_read);
      if (bytes_read > 0 && bytes_read <= 20) {
        std::string hex_str;
        for (size_t i = 0; i < bytes_read; ++i) {
          char hex[4];
          snprintf(hex, sizeof(hex), "%02X ", temp_buffer[i]);
          hex_str += hex;
        }
        RCLCPP_INFO_THROTTLE(this->get_logger(), *this->get_clock(), 2000,
                            "原始数据: %s", hex_str.c_str());
      }
      
      // 添加到缓冲区
      serial_buffer_.insert(serial_buffer_.end(), temp_buffer.begin(), temp_buffer.begin() + bytes_read);
      
      // 解析数据
      parseE08Data(serial_buffer_);
      
      // 清理过大的缓冲区
      if (serial_buffer_.size() > 500) {
        RCLCPP_WARN(this->get_logger(), "缓冲区过大(%zu)，清空", serial_buffer_.size());
        serial_buffer_.clear();
      }
      
      last_serial_read_ = this->now();
    }
  } catch (const std::exception& e) {
    RCLCPP_WARN_THROTTLE(this->get_logger(), *this->get_clock(), 5000,
                         "串口读取错误: %s", e.what());
  }
}

bool E08UltrasonicNode::parseE08Data(const std::vector<uint8_t>& buffer)
{
  // E08 数据格式(实际是10字节,不是11字节):
  // 帧头(0xFF) + Data1_H + Data1_L + Data2_H + Data2_L + Data3_H + Data3_L + Data4_H + Data4_L + SUM
  // 总共: 1 + 8 + 1 = 10字节
  
  const size_t FRAME_SIZE = 10;  // 实际是10字节
  
  if (buffer.size() < FRAME_SIZE) {
    return false;
  }
  
  // 查找帧头 0xFF
  for (size_t i = 0; i <= buffer.size() - FRAME_SIZE; ++i) {
    if (buffer[i] == 0xFF) {
      // 提取一帧数据
      std::vector<uint8_t> frame(buffer.begin() + i, buffer.begin() + i + FRAME_SIZE);
      
      // 打印完整帧数据用于调试
      std::string frame_hex;
      for (size_t j = 0; j < frame.size(); ++j) {
        char hex[4];
        snprintf(hex, sizeof(hex), "%02X ", frame[j]);
        frame_hex += hex;
      }
      RCLCPP_INFO_THROTTLE(this->get_logger(), *this->get_clock(), 2000,
                          "收到数据帧(10字节): %s", frame_hex.c_str());
      
      // 验证校验和
      if (!validateChecksum(frame)) {
        RCLCPP_WARN_THROTTLE(this->get_logger(), *this->get_clock(), 5000,
                            "校验和错误，跳过此帧");
        continue;
      }
      
      // 解析4个接口的数据 (数据从位置1开始,不是位置2)
      for (int port = 1; port <= 4; ++port) {
        int data_index = 1 + (port - 1) * 2;  // 从位置1开始
        uint16_t distance_mm = (frame[data_index] << 8) | frame[data_index + 1];
        double distance_m = distance_mm / 1000.0;  // 转换为米
        
        // 详细调试信息
        RCLCPP_DEBUG(this->get_logger(), "  接口%d: [%d][%d] = 0x%02X%02X = %u mm = %.3f m", 
                    port, data_index, data_index+1,
                    frame[data_index], frame[data_index + 1], 
                    distance_mm, distance_m);
        
        // 处理异常值
        if (distance_mm == 0xFFFD) {
          // 0xFFFD = 传感器连接但无响应 - 这是硬件问题!
          RCLCPP_ERROR_THROTTLE(this->get_logger(), *this->get_clock(), 5000,
                              "🔴 接口%d: 传感器异常(0xFFFD) - 硬件故障!", port);
          RCLCPP_ERROR_THROTTLE(this->get_logger(), *this->get_clock(), 10000,
                              "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━");
          RCLCPP_ERROR_THROTTLE(this->get_logger(), *this->get_clock(), 10000,
                              "   ⚠️  硬件故障诊断指南：");
          RCLCPP_ERROR_THROTTLE(this->get_logger(), *this->get_clock(), 10000,
                              "   1️⃣  检查 DYP-A21 供电：VCC = 5V ± 0.25V");
          RCLCPP_ERROR_THROTTLE(this->get_logger(), *this->get_clock(), 10000,
                              "   2️⃣  检查接线（注意交叉）：DYP-TX → E08-RX, DYP-RX → E08-TX");
          RCLCPP_ERROR_THROTTLE(this->get_logger(), *this->get_clock(), 10000,
                              "   3️⃣  检查传感器工作模式：需要 UART 受控输出模式");
          RCLCPP_ERROR_THROTTLE(this->get_logger(), *this->get_clock(), 10000,
                              "   4️⃣  尝试更换传感器，可能已损坏");
          RCLCPP_ERROR_THROTTLE(this->get_logger(), *this->get_clock(), 10000,
                              "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━");
          distance_m = 4.0;  // 设置为最大量程
        } else if (distance_mm == 0xFFFF) {
          // 0xFFFF = 未连接传感器
          RCLCPP_WARN_THROTTLE(this->get_logger(), *this->get_clock(), 10000,
                              "⚪ 接口%d: 未连接传感器(0xFFFF) - 正常（未使用的接口）", port);
          distance_m = 4.0;
        } else if (distance_mm < 20 || distance_mm > 4000) {
          // 超出有效范围
          RCLCPP_WARN_THROTTLE(this->get_logger(), *this->get_clock(), 5000,
                              "⚠️  接口%d: 数据超出范围 %u mm", port, distance_mm);
          distance_m = 4.0;
        }
        
        // 只处理我们配置的传感器
        if (sensors_.find(port) != sensors_.end()) {
          publishSensorData(port, distance_m);
        }
      }
      
      // 移除已处理的数据
      serial_buffer_.erase(serial_buffer_.begin(), serial_buffer_.begin() + i + FRAME_SIZE);
      return true;
    }
  }
  
  return false;
}

uint8_t E08UltrasonicNode::calculateChecksum(const std::vector<uint8_t>& data)
{
  // SUM = (帧头 + 地址 + Data1_H + Data1_L + ... + Data4_L) & 0x00FF
  // 求和校验: 所有字节相加取低8位
  uint16_t sum = 0;
  for (size_t i = 0; i < data.size() - 1; ++i) {  // 不包括最后一个字节(SUM)
    sum += data[i];
  }
  return sum & 0x00FF;
}

bool E08UltrasonicNode::validateChecksum(const std::vector<uint8_t>& data)
{
  if (data.size() < 10) {  // 10字节格式
    return false;
  }
  
  uint8_t calculated = calculateChecksum(data);
  uint8_t received = data[9];  // 校验和在第10个字节(索引9)
  
  if (calculated != received) {
    RCLCPP_DEBUG(this->get_logger(), "校验和错误: 计算=%02X, 接收=%02X", calculated, received);
    return false;
  }
  
  return true;
}

void E08UltrasonicNode::publishSensorData(int port, double distance)
{
  auto it = sensors_.find(port);
  if (it == sensors_.end()) {
    return;
  }
  
  const SensorConfig& config = it->second;
  
  // 创建Range消息
  auto msg = sensor_msgs::msg::Range();
  msg.header.stamp = this->now();
  msg.header.frame_id = config.frame_id;
  msg.radiation_type = sensor_msgs::msg::Range::ULTRASOUND;
  msg.field_of_view = config.field_of_view;
  msg.min_range = config.min_range;
  msg.max_range = config.max_range;
  msg.range = distance;
  
  // 发布数据
  range_publishers_[port]->publish(msg);
  
  // 更新状态
  current_distances_[port] = distance;
  last_data_time_[port] = this->now();
  
  // 根据距离显示不同级别的日志
  if (distance < 0.3) {
    RCLCPP_WARN_THROTTLE(this->get_logger(), *this->get_clock(), 1000,
                         "🔴 %s: %.3fm (近距离!)", config.name.c_str(), distance);
  } else if (distance < 0.8) {
    RCLCPP_INFO_THROTTLE(this->get_logger(), *this->get_clock(), 2000,
                         "🟡 %s: %.3fm", config.name.c_str(), distance);
  } else {
    RCLCPP_DEBUG(this->get_logger(), "🟢 %s: %.3fm", config.name.c_str(), distance);
  }
}

void E08UltrasonicNode::sendTriggerCommand()
{
  if (!serial_port_ || !serial_port_->isOpen()) {
    return;
  }
  
  try {
    // E08受控输出模式的触发指令 (从Windows日志确认)
    // TX: FF FF 00 (3字节)
    uint8_t trigger_cmd[3] = {0xFF, 0xFF, 0x00};
    size_t bytes_written = serial_port_->write(trigger_cmd, 3);
    serial_port_->flush();
    
    RCLCPP_INFO_THROTTLE(this->get_logger(), *this->get_clock(), 5000,
                         "发送触发指令: FF FF 00 (写入%zu字节)", bytes_written);
  } catch (const std::exception& e) {
    RCLCPP_WARN_THROTTLE(this->get_logger(), *this->get_clock(), 5000,
                         "发送触发指令失败: %s", e.what());
  }
}

} // namespace wheeltec_csb

int main(int argc, char** argv)
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<wheeltec_csb::E08UltrasonicNode>();
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}



