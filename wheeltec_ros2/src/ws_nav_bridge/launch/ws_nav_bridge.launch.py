#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
WebSocket导航桥接节点启动文件
"""

import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    # 获取包的共享目录
    pkg_share = get_package_share_directory('ws_nav_bridge')
    
    # 配置文件路径
    default_params_file = os.path.join(pkg_share, 'config', 'ws_nav_bridge_params.yaml')
    
    # 声明启动参数
    declare_robot_id = DeclareLaunchArgument(
        'robot_id',
        default_value='',  # 留空，从配置文件读取
        description='机器人ID（留空则从robot_id.yaml读取）'
    )
    
    declare_params_file = DeclareLaunchArgument(
        'params_file',
        default_value=default_params_file,
        description='参数文件路径'
    )
    
    # WebSocket导航桥接节点
    ws_nav_bridge_node = Node(
        package='ws_nav_bridge',
        executable='ws_nav_bridge_node',
        name='ws_nav_bridge_node',
        output='screen',
        parameters=[
            LaunchConfiguration('params_file'),
            # 只有当robot_id非空时才覆盖
            {'robot_id': LaunchConfiguration('robot_id')}
        ],
        emulate_tty=True
    )
    
    return LaunchDescription([
        declare_robot_id,
        declare_params_file,
        ws_nav_bridge_node
    ])

