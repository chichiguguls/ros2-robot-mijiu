#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UWB Follower Node for ROS2
Subscribes to UWB tag position data and controls robot to follow the tag
"""

import rclpy
import time
import numpy as np
from geometry_msgs.msg import Twist, Vector3
from std_msgs.msg import String
from math import copysign, radians, degrees
from rclpy.node import Node
from rclpy.qos import QoSProfile


class UwbFollower(Node):
    """UWB Tag Follower using PID control"""
    
    def __init__(self):
        """Initialize UWB follower node"""
        
        super().__init__('uwb_follower')
        
        # Target parameters
        self.declare_parameter('goal_distance', 0.8)
        self.goal_distance = self.get_parameter('goal_distance').get_parameter_value().double_value
        
        self.declare_parameter('goal_azimuth', 0.0)
        self.goal_azimuth = self.get_parameter('goal_azimuth').get_parameter_value().double_value
        
        # PID parameters for angle control
        self.declare_parameter('angular_p', 1.5)
        self.angular_p = self.get_parameter('angular_p').get_parameter_value().double_value
        
        self.declare_parameter('angular_i', 0.0)
        self.angular_i = self.get_parameter('angular_i').get_parameter_value().double_value
        
        self.declare_parameter('angular_d', 0.02)
        self.angular_d = self.get_parameter('angular_d').get_parameter_value().double_value
        
        # PID parameters for distance control
        self.declare_parameter('distance_p', 0.5)
        self.distance_p = self.get_parameter('distance_p').get_parameter_value().double_value
        
        self.declare_parameter('distance_i', 0.0)
        self.distance_i = self.get_parameter('distance_i').get_parameter_value().double_value
        
        self.declare_parameter('distance_d', 0.005)
        self.distance_d = self.get_parameter('distance_d').get_parameter_value().double_value
        
        # Speed limits
        self.declare_parameter('max_linear_speed', 0.4)
        self.max_linear_speed = self.get_parameter('max_linear_speed').get_parameter_value().double_value
        
        self.declare_parameter('max_angular_speed', 0.4)
        self.max_angular_speed = self.get_parameter('max_angular_speed').get_parameter_value().double_value
        
        # Deadzone parameters
        self.declare_parameter('distance_deadzone', 0.1)
        self.distance_deadzone = self.get_parameter('distance_deadzone').get_parameter_value().double_value
        
        self.declare_parameter('angle_deadzone', 0.02)
        self.angle_deadzone = self.get_parameter('angle_deadzone').get_parameter_value().double_value
        
        # Safety parameters
        self.declare_parameter('max_follow_distance', 5.0)
        self.max_follow_distance = self.get_parameter('max_follow_distance').get_parameter_value().double_value
        
        self.declare_parameter('min_follow_distance', 0.3)
        self.min_follow_distance = self.get_parameter('min_follow_distance').get_parameter_value().double_value
        
        self.declare_parameter('uwb_timeout', 2.0)
        self.uwb_timeout = self.get_parameter('uwb_timeout').get_parameter_value().double_value
        
        # Create PID controller
        self.PID_controller = SimplePID(
            [0.0, self.goal_distance],
            [self.angular_p, self.distance_p],
            [self.angular_i, self.distance_i],
            [self.angular_d, self.distance_d],
            self.angle_deadzone,
            self.distance_deadzone
        )
        
        self.get_logger().info('=== UWB Follower Node Started ===')
        self.get_logger().info(f'Goal: distance={self.goal_distance}m, azimuth={self.goal_azimuth}deg')
        self.get_logger().info(f'PID(Angle): P={self.angular_p}, I={self.angular_i}, D={self.angular_d}')
        self.get_logger().info(f'PID(Distance): P={self.distance_p}, I={self.distance_i}, D={self.distance_d}')
        self.get_logger().info(f'Speed limits: linear={self.max_linear_speed}m/s, angular={self.max_angular_speed}rad/s')
        
        # Publishers and subscribers
        qos = QoSProfile(depth=10)
        
        self.cmd_vel_publisher = self.create_publisher(Twist, '/cmd_vel', qos)
        
        self.uwb_subscriber = self.create_subscription(
            Vector3,
            '/tag_trans_data',
            self.uwb_callback,
            qos)
        
        # State variables
        self.move_cmd = Twist()
        self.move_cmd.linear.x = 0.0
        self.move_cmd.angular.z = 0.0
        
        self.last_uwb_time = self.get_clock().now()
        
        self.timeout_timer = self.create_timer(0.1, self.check_uwb_timeout)
        
        self.get_logger().info('Waiting for UWB data from /tag_trans_data...')
    
    def uwb_callback(self, msg):
        """UWB data callback - Calculate and publish velocity commands"""
        
        self.last_uwb_time = self.get_clock().now()
        
        # Convert raw data to standard units
        current_distance = msg.x / 100.0  # Raw value / 100 = meters
        current_azimuth_deg = msg.y       # Raw value = degrees
        
        # Data validation
        if current_distance <= 0.0:
            self.get_logger().warn('Invalid UWB data: distance <= 0, stopping')
            self.stop_moving()
            return
        
        # Distance range check
        if current_distance > self.max_follow_distance or current_distance < self.min_follow_distance:
            self.get_logger().warn(
                f'UWB distance out of range [{self.min_follow_distance}m, {self.max_follow_distance}m], '
                f'stopping. Current distance: {current_distance:.2f}m'
            )
            self.stop_moving()
            return
        
        # Convert azimuth to radians for PID controller
        current_azimuth_rad = radians(current_azimuth_deg)
        
        # Calculate velocities using PID controller
        [uncliped_angular_speed, uncliped_linear_speed] = self.PID_controller.update(
            [current_azimuth_rad, current_distance]
        )
        
        # Apply speed limits
        angular_speed = np.clip(-uncliped_angular_speed, -self.max_angular_speed, self.max_angular_speed)
        linear_speed = np.clip(-uncliped_linear_speed, -self.max_linear_speed, self.max_linear_speed)
        
        # Publish velocity command
        self.move_cmd.linear.x = linear_speed
        self.move_cmd.linear.y = 0.0
        self.move_cmd.linear.z = 0.0
        self.move_cmd.angular.x = 0.0
        self.move_cmd.angular.y = 0.0
        self.move_cmd.angular.z = angular_speed
        self.cmd_vel_publisher.publish(self.move_cmd)
        
        # Log tracking info
        distance_error = current_distance - self.goal_distance
        angle_error_deg = current_azimuth_deg - self.goal_azimuth
        
        self.get_logger().info(
            f'Tracking - Raw: D={msg.x:.0f}, A={msg.y:.0f} | '
            f'Converted: dist={current_distance:.2f}m (err: {distance_error:+.2f}m), '
            f'azimuth={current_azimuth_deg:+.1f}deg (err: {angle_error_deg:+.1f}deg) | '
            f'Control: linear={linear_speed:+.3f}m/s, angular={angular_speed:+.3f}rad/s'
        )
    
    def stop_moving(self):
        """Stop robot movement"""
        self.move_cmd.linear.x = 0.0
        self.move_cmd.angular.z = 0.0
        self.cmd_vel_publisher.publish(self.move_cmd)
        self.get_logger().warn('Robot stopped')
    
    def check_uwb_timeout(self):
        """Check if UWB data has timed out"""
        time_since_last_uwb = (self.get_clock().now() - self.last_uwb_time).nanoseconds / 1e9
        if time_since_last_uwb > self.uwb_timeout:
            self.get_logger().warn(f'UWB data timeout ({self.uwb_timeout}s), stopping')
            self.stop_moving()


class SimplePID:
    """Simple discrete PID controller"""
    
    def __init__(self, target, P, I, D, angle_deadzone=0.1, distance_deadzone=0.1):
        """Initialize PID controller"""
        
        # Parameter shape validation
        if(not(np.size(P)==np.size(I)==np.size(D)) or 
           ((np.size(target)==1) and np.size(P)!=1) or 
           (np.size(target)!=1 and (np.size(P) != np.size(target) and (np.size(P) != 1)))):
            raise TypeError('PID parameter shapes incompatible')
        
        # Store PID parameters
        self.Kp = np.array(P)
        self.Ki = np.array(I)
        self.Kd = np.array(D)
        self.setPoint = np.array(target)
        
        # Initialize internal state
        self.last_error = 0
        self.integrator = 0
        self.integrator_max = float('inf')
        self.timeOfLastCall = None
        
        # Deadzone parameters
        self.angle_deadzone = angle_deadzone
        self.distance_deadzone = distance_deadzone
    
    def update(self, current_value):
        """Update PID controller and calculate control output"""
        
        current_value = np.array(current_value)
        
        # Check input dimension
        if(np.size(current_value) != np.size(self.setPoint)):
            raise TypeError('Current value and target dimension mismatch')
        
        # First call: cannot calculate time interval
        if(self.timeOfLastCall is None):
            self.timeOfLastCall = time.perf_counter()
            return np.zeros(np.size(current_value))
        
        # Calculate error
        error = self.setPoint - current_value
        
        # Apply deadzone
        if abs(error[0]) < self.angle_deadzone:
            error[0] = 0
        
        if abs(error[1]) < self.distance_deadzone:
            error[1] = 0
        
        # Dynamic gain adjustment for close distances
        if error[1] > 0 and self.setPoint[1] < 1.2:
            error[1] = error[1] * (1.2 / self.setPoint[1]) * 0.7
        
        # P term
        P = error
        
        # Calculate time interval
        currentTime = time.perf_counter()
        deltaT = (currentTime - self.timeOfLastCall)
        
        # I term
        self.integrator = self.integrator + (error * deltaT)
        I = self.integrator
        
        # D term
        D = (error - self.last_error) / deltaT
        
        # Update state
        self.last_error = error
        self.timeOfLastCall = currentTime
        
        # Return PID output
        return self.Kp * P + self.Ki * I + self.Kd * D


def main(args=None):
    """Main function to start UWB follower node"""
    rclpy.init(args=args)
    uwb_follower = UwbFollower()
    
    try:
        rclpy.spin(uwb_follower)
    except KeyboardInterrupt:
        uwb_follower.get_logger().info('Node interrupted, stopping')
        uwb_follower.stop_moving()
    finally:
        uwb_follower.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
