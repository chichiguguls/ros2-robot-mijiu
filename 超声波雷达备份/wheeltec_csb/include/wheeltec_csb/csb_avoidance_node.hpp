#ifndef WHEELTEC_CSB__CSB_AVOIDANCE_NODE_HPP_
#define WHEELTEC_CSB__CSB_AVOIDANCE_NODE_HPP_

#include <rclcpp/rclcpp.hpp>
#include <sensor_msgs/msg/range.hpp>
#include <geometry_msgs/msg/twist.hpp>
#include <std_msgs/msg/bool.hpp>

#include <string>
#include <map>

namespace wheeltec_csb
{

// 避障状态
enum class AvoidanceState {
  NORMAL,           // 正常运动
  FRONT_WARNING,    // 前方警告
  FRONT_EMERGENCY,  // 前方紧急
  BACK_WARNING,     // 后方警告
  BACK_EMERGENCY    // 后方紧急
};

// 传感器数据
struct SensorData {
  double range;
  rclcpp::Time timestamp;
  bool valid;
};

class CSBAvoidanceNode : public rclcpp::Node
{
public:
  CSBAvoidanceNode();
  ~CSBAvoidanceNode() = default;

private:
  // 初始化
  void initializeParameters();
  
  // 回调函数
  void frontRangeCallback(const sensor_msgs::msg::Range::SharedPtr msg);
  void middleRangeCallback(const sensor_msgs::msg::Range::SharedPtr msg);
  void backRangeCallback(const sensor_msgs::msg::Range::SharedPtr msg);
  void cmdVelCallback(const geometry_msgs::msg::Twist::SharedPtr msg);
  void timerCallback();
  
  // 避障逻辑
  geometry_msgs::msg::Twist processAvoidance(const geometry_msgs::msg::Twist& input_cmd);
  AvoidanceState determineState();
  bool isSensorValid(const SensorData& data);
  double getMinDistance(bool use_front, bool use_middle, bool use_back);
  
  // 订阅器
  rclcpp::Subscription<sensor_msgs::msg::Range>::SharedPtr front_range_sub_;
  rclcpp::Subscription<sensor_msgs::msg::Range>::SharedPtr middle_range_sub_;
  rclcpp::Subscription<sensor_msgs::msg::Range>::SharedPtr back_range_sub_;
  rclcpp::Subscription<geometry_msgs::msg::Twist>::SharedPtr cmd_vel_sub_;
  
  // 发布器
  rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr cmd_vel_pub_;
  rclcpp::Publisher<std_msgs::msg::Bool>::SharedPtr obstacle_detected_pub_;
  
  // 定时器
  rclcpp::TimerBase::SharedPtr timer_;
  
  // 传感器数据
  std::map<std::string, SensorData> sensor_data_;
  
  // 输入命令
  geometry_msgs::msg::Twist input_cmd_;
  bool has_input_cmd_;
  
  // 参数
  bool enable_avoidance_;
  double safety_distance_;
  double warning_distance_;
  double emergency_distance_;
  double max_linear_vel_;
  double max_angular_vel_;
  double min_linear_vel_;
  double avoidance_angular_vel_;
  double turn_angle_;
  double sensor_timeout_;
  
  // 传感器权重
  std::map<std::string, double> sensor_weights_;
  
  // 前进/后退模式传感器使用配置
  struct ModeConfig {
    bool use_front;
    bool use_middle;
    bool use_back;
  };
  ModeConfig forward_mode_;
  ModeConfig backward_mode_;
  
  // 状态
  AvoidanceState current_state_;
  rclcpp::Time last_cmd_time_;
};

} // namespace wheeltec_csb

#endif // WHEELTEC_CSB__CSB_AVOIDANCE_NODE_HPP_


