import os
from ament_index_python.packages import get_package_share_directory
from launch_ros.actions import Node
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time', default='false')

    # 获取各个包的路径
    wheeltec_robot_dir = get_package_share_directory('turn_on_wheeltec_robot')
    wheeltec_launch_dir = os.path.join(wheeltec_robot_dir, 'launch')
    
    wheeltec_nav_dir = get_package_share_directory('wheeltec_nav2')
    wheeltec_nav_launch_dir = os.path.join(wheeltec_nav_dir, 'launch')
    
    wheeltec_ultrasonic_dir = get_package_share_directory('wheeltec_ultrasonic')
    wheeltec_ultrasonic_launch_dir = os.path.join(wheeltec_ultrasonic_dir, 'launch')

    # 地图文件路径
    map_dir = os.path.join(wheeltec_nav_dir, 'map')
    map_file = LaunchConfiguration('map', default=os.path.join(map_dir, 'WHEELTEC.yaml'))

    # 导航参数文件路径 - 使用集成超声波的配置
    param_dir = os.path.join(wheeltec_nav_dir, 'param', 'wheeltec_params')
    param_file = LaunchConfiguration('params', default=os.path.join(
        param_dir, 'param_mini_diff_ultrasonic_integrated.yaml'))

    return LaunchDescription([
        # 声明启动参数
        DeclareLaunchArgument(
            'map',
            default_value=map_file,
            description='Full path to map file to load'),

        DeclareLaunchArgument(
            'params',
            default_value=param_file,
            description='Full path to param file to load'),

        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use simulation time if true'),

        DeclareLaunchArgument(
            'ultrasonic_serial_port',
            default_value='/dev/ttyUSB0',
            description='超声波传感器串口设备路径'),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                [wheeltec_ultrasonic_launch_dir, '/ultrasonic_sensor.launch.py']),
            launch_arguments={
                'use_avoidance': 'false',
                'serial_port': LaunchConfiguration('ultrasonic_serial_port')
            }.items(),
        ),

        # 启动多点导航循环节点
        Node(
            name='waypoint_cycle',
            package='nav2_waypoint_cycle',
            executable='nav2_waypoint_cycle',
            output='screen'
        ),

        # 启动机器人基础功能
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                [wheeltec_launch_dir, '/turn_on_wheeltec_robot.launch.py']),
            launch_arguments={'use_sim_time': use_sim_time}.items(),
        ),

        # 启动激光雷达
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                [wheeltec_launch_dir, '/wheeltec_lidar.launch.py']),
            launch_arguments={'use_sim_time': use_sim_time}.items(),
        ),

        # 启动导航系统（使用集成超声波的配置）
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                [wheeltec_nav_launch_dir, '/bringup_launch.py']),
            launch_arguments={
                'map': map_file,
                'use_sim_time': use_sim_time,
                'params_file': param_file,
                'slam': 'False',
                'autostart': 'true',
            }.items(),
        ),
    ])





