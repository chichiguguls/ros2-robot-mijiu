#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
WebSocket跟随控制节点启动文件
用于启动robot_13频道的跟随控制功能
"""

from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
import os

def generate_launch_description():
    # 声明启动参数
    robot_id_arg = DeclareLaunchArgument(
        'robot_id',
        default_value='robot_13',
        description='机器人ID（WebSocket频道）'
    )
    
    websocket_server_arg = DeclareLaunchArgument(
        'websocket_server',
        default_value='ws://websocket.lovelyrobot.cn:8874',
        description='WebSocket服务器地址'
    )
    
    follow_script_path_arg = DeclareLaunchArgument(
        'follow_script_path',
        default_value=os.path.expanduser('~/wheeltec_ros2/start_uwb_and_usart.sh'),
        description='UWB跟随脚本路径'
    )
    
    reconnect_interval_arg = DeclareLaunchArgument(
        'reconnect_interval',
        default_value='5.0',
        description='WebSocket重连间隔（秒）'
    )
    
    linear_speed_arg = DeclareLaunchArgument(
        'linear_speed',
        default_value='0.3',
        description='遥控模式线速度（m/s）'
    )
    
    angular_speed_arg = DeclareLaunchArgument(
        'angular_speed',
        default_value='0.5',
        description='遥控模式角速度（rad/s）'
    )
    
    # WebSocket跟随控制节点
    ws_follow_control_node = Node(
        package='ws_nav_bridge',
        executable='ws_follow_control_node',
        name='ws_follow_control',
        output='screen',
        parameters=[{
            'robot_id': LaunchConfiguration('robot_id'),
            'websocket_server': LaunchConfiguration('websocket_server'),
            'follow_script_path': LaunchConfiguration('follow_script_path'),
            'reconnect_interval': LaunchConfiguration('reconnect_interval'),
            'linear_speed': LaunchConfiguration('linear_speed'),
            'angular_speed': LaunchConfiguration('angular_speed'),
        }]
    )
    
    return LaunchDescription([
        robot_id_arg,
        websocket_server_arg,
        follow_script_path_arg,
        reconnect_interval_arg,
        linear_speed_arg,
        angular_speed_arg,
        ws_follow_control_node,
    ])



