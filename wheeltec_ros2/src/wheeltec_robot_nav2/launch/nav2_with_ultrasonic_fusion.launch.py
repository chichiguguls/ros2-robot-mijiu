#!/usr/bin/env python3
"""
Nav2导航 + 超声波融合避障 集成启动文件
功能：同时启动Nav2导航和超声波传感器融合系统
作者：Wheeltec Team
日期：2025-10-18
"""

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, GroupAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node, PushRosNamespace


def generate_launch_description():
    # 获取包路径
    nav2_dir = get_package_share_directory('wheeltec_nav2')
    csb_dir = get_package_share_directory('wheeltec_csb')
    
    # 启动参数
    use_sim_time = LaunchConfiguration('use_sim_time', default='false')
    map_yaml_file = LaunchConfiguration('map')
    params_file = LaunchConfiguration('params_file')
    serial_port = LaunchConfiguration('serial_port', default='/dev/ultrasonic')
    
    # 声明启动参数
    declare_use_sim_time_cmd = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Use simulation (Gazebo) clock if true')
    
    declare_map_yaml_cmd = DeclareLaunchArgument(
        'map',
        default_value=os.path.join(nav2_dir, 'map', 'WHEELTEC.yaml'),
        description='Full path to map yaml file to load')
    
    declare_params_file_cmd = DeclareLaunchArgument(
        'params_file',
        default_value=os.path.join(
            nav2_dir, 'param', 'wheeltec_params', 'param_senior_diff.yaml'),
        description='Full path to the ROS2 parameters file to use for Nav2')
    
    declare_serial_port_cmd = DeclareLaunchArgument(
        'serial_port',
        default_value='/dev/ultrasonic',
        description='Serial port for E08 ultrasonic module')
    
    # ==================== 1. Nav2 导航系统 ====================
    nav2_bringup = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_dir, 'launch', 'wheeltec_nav2.launch.py')),
        launch_arguments={
            'map': map_yaml_file,
            'use_sim_time': use_sim_time,
            'params_file': params_file,
        }.items()
    )
    
    # ==================== 2. E08超声波传感器节点 ====================
    e08_ultrasonic_node = Node(
        package='wheeltec_csb',
        executable='e08_ultrasonic_node',
        name='e08_ultrasonic_node',
        output='screen',
        parameters=[
            os.path.join(csb_dir, 'config', 'e08_ultrasonic_params.yaml'),
            {'serial_port': serial_port}
        ]
    )
    
    # ==================== 3. 超声波到LaserScan转换节点 ====================
    ultrasonic_to_laserscan_node = Node(
        package='wheeltec_csb',
        executable='ultrasonic_to_laserscan_node.py',
        name='ultrasonic_to_laserscan',
        output='screen',
        parameters=[{
            'scan_frame': 'base_link',
            'publish_rate': 10.0,
            'range_min': 0.02,  # 2cm最小距离，充分利用超声波性能
            'range_max': 2.0,   # 2m最大距离，近距离避障
            # 传感器实际位置（基于base_link坐标系）
            'front_x': 0.0,
            'front_y': 0.15,
            'front_z': 0.31,
            'middle_x': 0.0,
            'middle_y': 0.13,
            'middle_z': 0.91,
            'back_x': 0.0,
            'back_y': -0.10,
            'back_z': 0.50,
            # 自身过滤：基于robot_footprint多边形判断（代码内部实现）
            # 即使紧邻墙壁启动，也能正确检测真实障碍物
        }]
    )
    
    # ==================== 组合所有节点 ====================
    ld = LaunchDescription()
    
    # 添加启动参数声明
    ld.add_action(declare_use_sim_time_cmd)
    ld.add_action(declare_map_yaml_cmd)
    ld.add_action(declare_params_file_cmd)
    ld.add_action(declare_serial_port_cmd)
    
    # 添加节点
    ld.add_action(nav2_bringup)
    ld.add_action(e08_ultrasonic_node)
    ld.add_action(ultrasonic_to_laserscan_node)
    
    return ld

