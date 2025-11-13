#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    # 获取包路径
    pkg_dir = get_package_share_directory('wheeltec_csb')
    config_file = os.path.join(pkg_dir, 'config', 'e08_ultrasonic_params.yaml')
    
    # 声明启动参数
    serial_port_arg = DeclareLaunchArgument(
        'serial_port',
        default_value='/dev/ultrasonic',
        description='E08一拖四超声波雷达串口设备路径'
    )
    
    use_avoidance_arg = DeclareLaunchArgument(
        'use_avoidance',
        default_value='true',
        description='是否启用避障功能'
    )
    
    # E08超声波传感器节点
    e08_sensor_node = Node(
        package='wheeltec_csb',
        executable='e08_ultrasonic_node',
        name='e08_ultrasonic_node',
        parameters=[
            config_file,
            {'serial_port': LaunchConfiguration('serial_port')}
        ],
        output='screen'
    )
    
    # CSB避障节点
    csb_avoidance_node = Node(
        package='wheeltec_csb',
        executable='csb_avoidance_node',
        name='csb_avoidance_node',
        parameters=[config_file],
        output='screen',
        remappings=[
            ('cmd_vel_raw', 'cmd_vel_raw'),
            ('cmd_vel', 'cmd_vel')
        ]
    )
    
    return LaunchDescription([
        serial_port_arg,
        use_avoidance_arg,
        e08_sensor_node,
        csb_avoidance_node,
    ])



