#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    # 获取包路径
    csb_pkg_dir = get_package_share_directory('wheeltec_csb')
    robot_pkg_dir = get_package_share_directory('turn_on_wheeltec_robot')
    
    # 启动参数
    serial_port_arg = DeclareLaunchArgument(
        'serial_port',
        default_value='/dev/ultrasonic',
        description='E08一拖四超声波雷达串口设备路径'
    )
    
    # 1. 启动底盘控制
    robot_base_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(robot_pkg_dir, 'launch', 'turn_on_wheeltec_robot.launch.py')
        )
    )
    
    # 2. 启动CSB超声波避障系统
    csb_ultrasonic_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(csb_pkg_dir, 'launch', 'csb_ultrasonic.launch.py')
        ),
        launch_arguments={
            'serial_port': LaunchConfiguration('serial_port'),
            'use_avoidance': 'true'
        }.items()
    )
    
    return LaunchDescription([
        serial_port_arg,
        robot_base_launch,
        csb_ultrasonic_launch,
    ])


