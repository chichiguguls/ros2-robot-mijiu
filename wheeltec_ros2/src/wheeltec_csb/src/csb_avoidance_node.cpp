#include "wheeltec_csb/csb_avoidance_node.hpp"

namespace wheeltec_csb
{

CSBAvoidanceNode::CSBAvoidanceNode()
: Node("csb_avoidance_node"),
  has_input_cmd_(false),
  current_state_(AvoidanceState::NORMAL)
{
  RCLCPP_INFO(this->get_logger(), "CSB避障节点启动");
  
  initializeParameters();
  
  // 初始化传感器数据
  sensor_data_["front"] = {0.0, this->now(), false};
  sensor_data_["middle"] = {0.0, this->now(), false};
  sensor_data_["back"] = {0.0, this->now(), false};
  
  // 创建订阅器
  front_range_sub_ = this->create_subscription<sensor_msgs::msg::Range>(
    "ultrasonic/front", 10,
    std::bind(&CSBAvoidanceNode::frontRangeCallback, this, std::placeholders::_1));
  
  middle_range_sub_ = this->create_subscription<sensor_msgs::msg::Range>(
    "ultrasonic/middle", 10,
    std::bind(&CSBAvoidanceNode::middleRangeCallback, this, std::placeholders::_1));
  
  back_range_sub_ = this->create_subscription<sensor_msgs::msg::Range>(
    "ultrasonic/back", 10,
    std::bind(&CSBAvoidanceNode::backRangeCallback, this, std::placeholders::_1));
  
  cmd_vel_sub_ = this->create_subscription<geometry_msgs::msg::Twist>(
    "cmd_vel_raw", 10,
    std::bind(&CSBAvoidanceNode::cmdVelCallback, this, std::placeholders::_1));
  
  // 创建发布器
  cmd_vel_pub_ = this->create_publisher<geometry_msgs::msg::Twist>("cmd_vel", 10);
  obstacle_detected_pub_ = this->create_publisher<std_msgs::msg::Bool>("obstacle_detected", 10);
  
  // 创建定时器 (10Hz)
  timer_ = this->create_wall_timer(
    std::chrono::milliseconds(100),
    std::bind(&CSBAvoidanceNode::timerCallback, this));
  
  last_cmd_time_ = this->now();
  
  RCLCPP_INFO(this->get_logger(), "CSB避障节点初始化完成");
  RCLCPP_INFO(this->get_logger(), "避障: %s", enable_avoidance_ ? "启用" : "禁用");
  RCLCPP_INFO(this->get_logger(), "安全距离: %.2fm, 警告距离: %.2fm", 
              safety_distance_, warning_distance_);
}

void CSBAvoidanceNode::initializeParameters()
{
  // 声明参数
  this->declare_parameter("enable_avoidance", true);
  this->declare_parameter("safety_distance", 0.40);
  this->declare_parameter("warning_distance", 0.80);
  this->declare_parameter("emergency_distance", 0.25);
  this->declare_parameter("max_linear_vel", 0.5);
  this->declare_parameter("max_angular_vel", 1.5);
  this->declare_parameter("min_linear_vel", 0.1);
  this->declare_parameter("avoidance_angular_vel", 0.8);
  this->declare_parameter("turn_angle", 45.0);
  this->declare_parameter("sensor_timeout", 2.0);
  
  // 获取参数
  enable_avoidance_ = this->get_parameter("enable_avoidance").as_bool();
  safety_distance_ = this->get_parameter("safety_distance").as_double();
  warning_distance_ = this->get_parameter("warning_distance").as_double();
  emergency_distance_ = this->get_parameter("emergency_distance").as_double();
  max_linear_vel_ = this->get_parameter("max_linear_vel").as_double();
  max_angular_vel_ = this->get_parameter("max_angular_vel").as_double();
  min_linear_vel_ = this->get_parameter("min_linear_vel").as_double();
  avoidance_angular_vel_ = this->get_parameter("avoidance_angular_vel").as_double();
  turn_angle_ = this->get_parameter("turn_angle").as_double();
  sensor_timeout_ = this->get_parameter("sensor_timeout").as_double();
  
  // 前进模式传感器使用（默认：前+中）
  forward_mode_.use_front = true;
  forward_mode_.use_middle = true;
  forward_mode_.use_back = false;
  
  // 后退模式传感器使用（默认：后）
  backward_mode_.use_front = false;
  backward_mode_.use_middle = false;
  backward_mode_.use_back = true;
  
  // 传感器权重
  sensor_weights_["front"] = 1.0;
  sensor_weights_["middle"] = 0.8;
  sensor_weights_["back"] = 1.0;
}

void CSBAvoidanceNode::frontRangeCallback(const sensor_msgs::msg::Range::SharedPtr msg)
{
  sensor_data_["front"].range = msg->range;
  sensor_data_["front"].timestamp = msg->header.stamp;
  sensor_data_["front"].valid = true;
  
  RCLCPP_DEBUG(this->get_logger(), "前方: %.3fm", msg->range);
}

void CSBAvoidanceNode::middleRangeCallback(const sensor_msgs::msg::Range::SharedPtr msg)
{
  sensor_data_["middle"].range = msg->range;
  sensor_data_["middle"].timestamp = msg->header.stamp;
  sensor_data_["middle"].valid = true;
  
  RCLCPP_DEBUG(this->get_logger(), "中部: %.3fm", msg->range);
}

void CSBAvoidanceNode::backRangeCallback(const sensor_msgs::msg::Range::SharedPtr msg)
{
  sensor_data_["back"].range = msg->range;
  sensor_data_["back"].timestamp = msg->header.stamp;
  sensor_data_["back"].valid = true;
  
  RCLCPP_DEBUG(this->get_logger(), "后方: %.3fm", msg->range);
}

void CSBAvoidanceNode::cmdVelCallback(const geometry_msgs::msg::Twist::SharedPtr msg)
{
  input_cmd_ = *msg;
  has_input_cmd_ = true;
  last_cmd_time_ = this->now();
}

void CSBAvoidanceNode::timerCallback()
{
  if (!has_input_cmd_) {
    return;
  }
  
  // 检查命令超时
  auto elapsed = (this->now() - last_cmd_time_).seconds();
  if (elapsed > 1.0) {
    // 命令超时，停止
    geometry_msgs::msg::Twist stop_cmd;
    cmd_vel_pub_->publish(stop_cmd);
    return;
  }
  
  // 处理避障
  auto output_cmd = processAvoidance(input_cmd_);
  
  // 发布命令
  cmd_vel_pub_->publish(output_cmd);
}

bool CSBAvoidanceNode::isSensorValid(const SensorData& data)
{
  if (!data.valid) {
    return false;
  }
  
  auto elapsed = (this->now() - data.timestamp).seconds();
  if (elapsed > sensor_timeout_) {
    return false;
  }
  
  return true;
}

double CSBAvoidanceNode::getMinDistance(bool use_front, bool use_middle, bool use_back)
{
  double min_dist = 999.0;
  
  if (use_front && isSensorValid(sensor_data_["front"])) {
    min_dist = std::min(min_dist, sensor_data_["front"].range);
  }
  
  if (use_middle && isSensorValid(sensor_data_["middle"])) {
    min_dist = std::min(min_dist, sensor_data_["middle"].range);
  }
  
  if (use_back && isSensorValid(sensor_data_["back"])) {
    min_dist = std::min(min_dist, sensor_data_["back"].range);
  }
  
  return min_dist;
}

AvoidanceState CSBAvoidanceNode::determineState()
{
  // 根据运动方向选择使用哪些传感器
  bool is_forward = input_cmd_.linear.x > 0.01;
  bool is_backward = input_cmd_.linear.x < -0.01;
  
  if (is_forward) {
    // 前进：使用前方和中部传感器
    double min_dist = getMinDistance(forward_mode_.use_front, 
                                      forward_mode_.use_middle, 
                                      forward_mode_.use_back);
    
    if (min_dist < emergency_distance_) {
      return AvoidanceState::FRONT_EMERGENCY;
    } else if (min_dist < safety_distance_) {
      return AvoidanceState::FRONT_WARNING;
    }
  } else if (is_backward) {
    // 后退：只使用后方传感器
    double min_dist = getMinDistance(backward_mode_.use_front,
                                      backward_mode_.use_middle,
                                      backward_mode_.use_back);
    
    if (min_dist < emergency_distance_) {
      return AvoidanceState::BACK_EMERGENCY;
    } else if (min_dist < safety_distance_) {
      return AvoidanceState::BACK_WARNING;
    }
  }
  
  return AvoidanceState::NORMAL;
}

geometry_msgs::msg::Twist CSBAvoidanceNode::processAvoidance(
  const geometry_msgs::msg::Twist& input_cmd)
{
  if (!enable_avoidance_) {
    return input_cmd;
  }
  
  geometry_msgs::msg::Twist output_cmd = input_cmd;
  
  // 获取三个传感器的距离数据
  double front_dist = isSensorValid(sensor_data_["front"]) ? sensor_data_["front"].range : 999.0;
  double middle_dist = isSensorValid(sensor_data_["middle"]) ? sensor_data_["middle"].range : 999.0;
  double back_dist = isSensorValid(sensor_data_["back"]) ? sensor_data_["back"].range : 999.0;
  
  // 判断运动方向
  bool is_forward = input_cmd.linear.x > 0.01;
  bool is_backward = input_cmd.linear.x < -0.01;
  bool is_turning = std::abs(input_cmd.angular.z) > 0.1;
  
  // 传感器融合：计算加权最小距离
  double min_dist = 999.0;
  std::string closest_sensor = "none";
  
  if (is_forward) {
    // 前进时：前方权重1.0，中部权重0.8，后方权重0.3（辅助）
    double front_weighted = front_dist * sensor_weights_["front"];
    double middle_weighted = middle_dist * sensor_weights_["middle"];
    double back_weighted = back_dist * 0.3;  // 后方只做辅助判断
    
    if (front_weighted < min_dist) {
      min_dist = front_weighted;
      closest_sensor = "front";
    }
    if (middle_weighted < min_dist) {
      min_dist = middle_weighted;
      closest_sensor = "middle";
    }
    
    // 实际最小距离（用于决策）
    min_dist = std::min(front_dist, middle_dist);
    
  } else if (is_backward) {
    // 后退时：后方权重1.0，前方和中部权重0.3（辅助）
    min_dist = back_dist;
    closest_sensor = "back";
    
  } else if (is_turning) {
    // 原地转向：全方位监控，取最小值
    min_dist = std::min({front_dist, middle_dist, back_dist});
    if (min_dist == front_dist) closest_sensor = "front";
    else if (min_dist == middle_dist) closest_sensor = "middle";
    else closest_sensor = "back";
  }
  
  // 障碍物检测标志
  bool obstacle_detected = false;
  
  // 融合避障决策
  if (min_dist < emergency_distance_) {
    // 紧急距离：立即停止
    output_cmd.linear.x = 0.0;
    output_cmd.linear.y = 0.0;
    output_cmd.linear.z = 0.0;
    
    // 如果是前进遇到障碍，尝试转向
    if (is_forward) {
      // 智能选择转向方向：检查左右哪边更安全
      bool turn_left = true;  // 默认左转
      
      // 简单策略：如果中部传感器检测到障碍，根据前方传感器位置判断
      if (middle_dist < front_dist) {
        turn_left = false;  // 中部更近，尝试右转
      }
      
      output_cmd.angular.z = turn_left ? avoidance_angular_vel_ : -avoidance_angular_vel_;
    } else {
      output_cmd.angular.z = 0.0;  // 其他情况保持不转
    }
    
    obstacle_detected = true;
    RCLCPP_WARN_THROTTLE(this->get_logger(), *this->get_clock(), 500,
                        "🔴 紧急停止！%s传感器: %.2fm < %.2fm", 
                        closest_sensor.c_str(), min_dist, emergency_distance_);
    
  } else if (min_dist < safety_distance_) {
    // 安全距离：停止前进/后退，但允许转向
    if (is_forward) {
      output_cmd.linear.x = 0.0;
      // 智能转向避障
      bool turn_left = (middle_dist < front_dist) ? false : true;
      output_cmd.angular.z = turn_left ? avoidance_angular_vel_ * 0.7 : -avoidance_angular_vel_ * 0.7;
      
      RCLCPP_WARN_THROTTLE(this->get_logger(), *this->get_clock(), 500,
                          "🟠 安全停止+转向！%s: %.2fm", closest_sensor.c_str(), min_dist);
    } else if (is_backward) {
      output_cmd.linear.x = 0.0;
      output_cmd.angular.z = input_cmd.angular.z;  // 保持原转向
      
      RCLCPP_WARN_THROTTLE(this->get_logger(), *this->get_clock(), 500,
                          "🟠 安全停止（后退）！%s: %.2fm", closest_sensor.c_str(), min_dist);
    }
    
    obstacle_detected = true;
    
  } else if (min_dist < warning_distance_) {
    // 警告距离：减速通过
    double scale = (min_dist - safety_distance_) / (warning_distance_ - safety_distance_);
    scale = std::max(0.3, std::min(1.0, scale));
    
    output_cmd.linear.x = input_cmd.linear.x * scale;
    
    // 前进时轻微转向
    if (is_forward && std::abs(input_cmd.angular.z) < 0.1) {
      bool turn_left = (middle_dist < front_dist) ? false : true;
      output_cmd.angular.z = turn_left ? avoidance_angular_vel_ * 0.3 : -avoidance_angular_vel_ * 0.3;
    }
    
    obstacle_detected = true;
    RCLCPP_INFO_THROTTLE(this->get_logger(), *this->get_clock(), 1000,
                        "🟡 警告减速！%s: %.2fm (速度×%.1f)", 
                        closest_sensor.c_str(), min_dist, scale);
    
  } else {
    // 正常通过
    RCLCPP_DEBUG(this->get_logger(), "✅ 正常运动 前%.2f 中%.2f 后%.2f", 
                front_dist, middle_dist, back_dist);
  }
  
  // 发布障碍物检测状态
  std_msgs::msg::Bool obstacle_msg;
  obstacle_msg.data = obstacle_detected;
  obstacle_detected_pub_->publish(obstacle_msg);
  
  // 限制速度
  output_cmd.linear.x = std::max(-max_linear_vel_, 
                                 std::min(max_linear_vel_, output_cmd.linear.x));
  output_cmd.angular.z = std::max(-max_angular_vel_,
                                  std::min(max_angular_vel_, output_cmd.angular.z));
  
  return output_cmd;
}

} // namespace wheeltec_csb

int main(int argc, char** argv)
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<wheeltec_csb::CSBAvoidanceNode>();
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}



