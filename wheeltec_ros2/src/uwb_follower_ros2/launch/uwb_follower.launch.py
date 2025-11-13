#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Launch file: uwb_follower.launch.py
Function: Start UWB tag follower node
"""

from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
	"""Generate launch description"""
	
	# Declare launch arguments
	goal_distance_arg = DeclareLaunchArgument(
		'goal_distance',
		default_value='0.8',
		description='Target following distance (meters)'
	)
	
	goal_azimuth_arg = DeclareLaunchArgument(
		'goal_azimuth',
		default_value='0.0',
		description='Target azimuth angle (degrees)'
	)
	
	max_linear_speed_arg = DeclareLaunchArgument(
		'max_linear_speed',
		default_value='0.3',
		description='Maximum linear speed (m/s)'
	)
	
	max_angular_speed_arg = DeclareLaunchArgument(
		'max_angular_speed',
		default_value='1.0',
		description='Maximum angular speed (rad/s)'
	)
	
	# Create UWB follower node
	uwb_follower_node = Node(
		package='uwb_follower_ros2',
		executable='uwb_follower.py',
		name='uwb_follower',
		output='screen',
		parameters=[{
			'goal_distance': LaunchConfiguration('goal_distance'),
			'goal_azimuth': LaunchConfiguration('goal_azimuth'),
			'max_linear_speed': LaunchConfiguration('max_linear_speed'),
			'max_angular_speed': LaunchConfiguration('max_angular_speed'),
		}],
		emulate_tty=True,
	)
	
	return LaunchDescription([
		goal_distance_arg,
		goal_azimuth_arg,
		max_linear_speed_arg,
		max_angular_speed_arg,
		uwb_follower_node,
	])

