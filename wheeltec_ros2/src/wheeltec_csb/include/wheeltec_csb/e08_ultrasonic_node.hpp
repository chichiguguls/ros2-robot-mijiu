#ifndef WHEELTEC_CSB__E08_ULTRASONIC_NODE_HPP_
#define WHEELTEC_CSB__E08_ULTRASONIC_NODE_HPP_

#include <rclcpp/rclcpp.hpp>
#include <sensor_msgs/msg/range.hpp>
#include <geometry_msgs/msg/transform_stamped.hpp>
#include <tf2_ros/static_transform_broadcaster.h>
#include <tf2/LinearMath/Quaternion.h>
#include <serial/serial.h>

#include <string>
#include <vector>
#include <map>
#include <memory>

namespace wheeltec_csb
{

// 传感器配置结构
struct SensorConfig
{
  std::string name;
  int port;              // 接口编号 1-4
  std::string frame_id;
  double x_offset;
  double y_offset;
  double z_offset;
  double yaw_offset;
  double min_range;
  double max_range;
  double field_of_view;
};

class E08UltrasonicNode : public rclcpp::Node
{
public:
  E08UltrasonicNode();
  ~E08UltrasonicNode();

private:
  // 初始化函数
  void initializeParameters();
  void initializeSerial();
  void initializeSensors();
  void publishStaticTransforms();
  
  // 数据处理
  void timerCallback();
  void readSerialData();
  bool parseE08Data(const std::vector<uint8_t>& buffer);
  void publishSensorData(int port, double distance);
  
  // E08数据解析
  uint8_t calculateChecksum(const std::vector<uint8_t>& data);
  bool validateChecksum(const std::vector<uint8_t>& data);
  
  // E08受控输出模式
  void sendTriggerCommand();
  
  // ROS2发布器
  std::map<int, rclcpp::Publisher<sensor_msgs::msg::Range>::SharedPtr> range_publishers_;
  std::shared_ptr<tf2_ros::StaticTransformBroadcaster> static_tf_broadcaster_;
  
  // 定时器
  rclcpp::TimerBase::SharedPtr timer_;
  
  // 串口
  std::unique_ptr<serial::Serial> serial_port_;
  std::vector<uint8_t> serial_buffer_;
  
  // 参数
  std::string serial_port_name_;
  int serial_baudrate_;
  std::string base_frame_;
  double publish_rate_;
  double sensor_timeout_;
  
  // 传感器配置
  std::map<int, SensorConfig> sensors_;  // port -> config
  std::map<int, double> current_distances_;  // port -> distance
  std::map<int, rclcpp::Time> last_data_time_;  // port -> time
  
  // 状态
  bool serial_initialized_;
  rclcpp::Time last_serial_read_;
};

} // namespace wheeltec_csb

#endif // WHEELTEC_CSB__E08_ULTRASONIC_NODE_HPP_



