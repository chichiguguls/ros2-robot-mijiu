#!/usr/bin/env python3

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    """
    生成简化版本的launch描述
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
    
    convert_to_png_arg = DeclareLaunchArgument(
        'convert_to_png',
        default_value='false',
        description='是否转换为PNG格式'
    )
    
    # 简化版地图上传节点
    simple_map_uploader_node = Node(
        package='map_uploader_ros2',
        executable='simple_map_uploader_node',
        name='simple_map_uploader_node',
        output='screen',
        parameters=[{
            'server_url': LaunchConfiguration('server_url'),
            'robot_no': LaunchConfiguration('robot_no'),
            'map_file_path': LaunchConfiguration('map_file_path'),
            'yaml_file_path': LaunchConfiguration('yaml_file_path'),
            'upload_interval': LaunchConfiguration('upload_interval'),
            'convert_to_png': LaunchConfiguration('convert_to_png'),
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
        convert_to_png_arg,
        simple_map_uploader_node,
    ])
