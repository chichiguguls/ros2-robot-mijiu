cmake_minimum_required(VERSION 3.8)
project(wheeltec_csb)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(tf2 REQUIRED)
find_package(tf2_ros REQUIRED)
find_package(serial REQUIRED)

# Include directories
include_directories(
  include
)

# E08 ultrasonic sensor node (UART auto output mode)
add_executable(e08_ultrasonic_node 
  src/e08_ultrasonic_node.cpp
)
ament_target_dependencies(e08_ultrasonic_node
  rclcpp
  std_msgs
  sensor_msgs
  geometry_msgs
  tf2
  tf2_ros
  serial
)

# CSB ultrasonic avoidance node
add_executable(csb_avoidance_node 
  src/csb_avoidance_node.cpp
)
ament_target_dependencies(csb_avoidance_node
  rclcpp
  std_msgs
  sensor_msgs
  geometry_msgs
)

# Install targets
install(TARGETS
  e08_ultrasonic_node
  csb_avoidance_node
  DESTINATION lib/${PROJECT_NAME}
)

# Install launch files
install(DIRECTORY
  launch
  DESTINATION share/${PROJECT_NAME}/
)

# Install config files
install(DIRECTORY
  config
  DESTINATION share/${PROJECT_NAME}/
)

# Install Python scripts (超声波转换节点)
install(PROGRAMS
  scripts/ultrasonic_to_laserscan_node.py
  DESTINATION lib/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()


