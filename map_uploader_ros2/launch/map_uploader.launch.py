#!/usr/bin/env python3

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    """
    生成launch描述
    """
    
    # 声明launch参数
    server_url_arg = DeclareLaunchArgument(
        'server_url',
        default_value='http://192.168.1.7:8877/rob/robController/convertPgmToPng',
        description='Java服务器URL'
    )
    
    robot_no_arg = DeclareLaunchArgument(
        'robot_no',
        default_value='"29"',
        description='机器人ID'
    )
    
    map_file_path_arg = DeclareLaunchArgument(
        'map_file_path',
        default_value='/home/wheeltec/wheeltec_ros2/src/wheeltec_robot_nav2/map/WHEELTEC.pgm',
        description='PGM地图文件路径'
    )
    
    yaml_file_path_arg = DeclareLaunchArgument(
        'yaml_file_path',
        default_value='/home/wheeltec/wheeltec_ros2/src/wheeltec_robot_nav2/map/WHEELTEC.yaml',
        description='YAML地图配置文件路径'
    )
    
    upload_interval_arg = DeclareLaunchArgument(
        'upload_interval',
        default_value='30.0',
        description='上传间隔时间（秒）'
    )
    
    # 地图上传节点
    map_uploader_node = Node(
        package='map_uploader_ros2',
        executable='map_uploader_node',
        name='map_uploader_node',
        output='screen',
        parameters=[{
            'server_url': LaunchConfiguration('server_url'),
            'robot_no': LaunchConfiguration('robot_no'),
            'map_file_path': LaunchConfiguration('map_file_path'),
            'yaml_file_path': LaunchConfiguration('yaml_file_path'),
            'upload_interval': LaunchConfiguration('upload_interval'),
        }],
        remappings=[
            # 如果需要重映射话题，在这里添加
        ]
    )
    
    return LaunchDescription([
        server_url_arg,
        robot_no_arg,
        map_file_path_arg,
        yaml_file_path_arg,
        upload_interval_arg,
        map_uploader_node,
    ])
