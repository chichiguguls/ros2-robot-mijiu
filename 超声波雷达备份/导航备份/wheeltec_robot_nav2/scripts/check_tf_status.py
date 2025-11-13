#!/usr/bin/env python3
"""
TF状态检查脚本
用于诊断TF变换链问题
"""

import rclpy
from rclpy.node import Node
from tf2_ros import Buffer, TransformListener
from tf2_ros.transform_listener import TransformListener
from geometry_msgs.msg import TransformStamped
import time

class TFStatusChecker(Node):
    def __init__(self):
        super().__init__('tf_status_checker')
        
        # TF2 buffer and listener
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        
        # 等待TF数据
        time.sleep(2.0)
        
        self.get_logger().info('🔍 TF状态检查器已启动')
        
        # 检查关键变换
        self.check_transforms()
        
        # 定时检查
        self.timer = self.create_timer(5.0, self.periodic_check)
    
    def check_transforms(self):
        """检查关键TF变换"""
        self.get_logger().info('=' * 50)
        self.get_logger().info('🔍 检查TF变换链状态')
        self.get_logger().info('=' * 50)
        
        # 定义需要检查的变换
        transforms_to_check = [
            ('map', 'odom'),
            ('odom', 'base_footprint'),
            ('base_footprint', 'laser'),
            ('map', 'base_footprint'),
            ('odom', 'laser'),
            ('map', 'laser')
        ]
        
        working_transforms = []
        failed_transforms = []
        
        for source, target in transforms_to_check:
            try:
                # 尝试获取变换
                transform = self.tf_buffer.lookup_transform(
                    target, source, rclpy.time.Time(), timeout=rclpy.duration.Duration(seconds=1.0))
                
                self.get_logger().info(f'✅ {source} -> {target}: 正常')
                working_transforms.append((source, target))
                
                # 显示变换信息
                trans = transform.transform.translation
                rot = transform.transform.rotation
                self.get_logger().info(
                    f'   位置: ({trans.x:.3f}, {trans.y:.3f}, {trans.z:.3f})')
                self.get_logger().info(
                    f'   旋转: ({rot.x:.3f}, {rot.y:.3f}, {rot.z:.3f}, {rot.w:.3f})')
                
            except Exception as e:
                self.get_logger().error(f'❌ {source} -> {target}: 失败')
                self.get_logger().error(f'   错误: {str(e)}')
                failed_transforms.append((source, target))
        
        # 总结
        self.get_logger().info('=' * 50)
        self.get_logger().info(f'📊 TF检查结果: {len(working_transforms)}/{len(transforms_to_check)} 正常')
        
        if failed_transforms:
            self.get_logger().warn('⚠️ 失败的变换:')
            for source, target in failed_transforms:
                self.get_logger().warn(f'   • {source} -> {target}')
            
            self.provide_solutions(failed_transforms)
        else:
            self.get_logger().info('🎉 所有TF变换正常！')
        
        self.get_logger().info('=' * 50)
    
    def provide_solutions(self, failed_transforms):
        """提供解决方案"""
        self.get_logger().info('💡 解决方案:')
        
        # 检查map相关问题
        map_issues = [tf for tf in failed_transforms if 'map' in tf]
        if map_issues:
            self.get_logger().info('🗺️ 地图框架问题:')
            self.get_logger().info('   1. 检查地图服务器是否运行:')
            self.get_logger().info('      ros2 node list | grep map_server')
            self.get_logger().info('   2. 检查AMCL定位是否运行:')
            self.get_logger().info('      ros2 node list | grep amcl')
            self.get_logger().info('   3. 在RViz中设置初始位置 (2D Pose Estimate)')
        
        # 检查odom相关问题
        odom_issues = [tf for tf in failed_transforms if 'odom' in tf and 'map' not in tf]
        if odom_issues:
            self.get_logger().info('🤖 里程计框架问题:')
            self.get_logger().info('   1. 检查机器人驱动是否运行:')
            self.get_logger().info('      ros2 topic list | grep odom')
            self.get_logger().info('   2. 启动机器人基础驱动:')
            self.get_logger().info('      ros2 launch turn_on_wheeltec_robot turn_on_wheeltec_robot.launch.py')
        
        # 检查laser相关问题
        laser_issues = [tf for tf in failed_transforms if 'laser' in tf]
        if laser_issues:
            self.get_logger().info('📡 激光雷达框架问题:')
            self.get_logger().info('   1. 检查激光雷达是否运行:')
            self.get_logger().info('      ros2 topic list | grep scan')
            self.get_logger().info('   2. 启动激光雷达驱动:')
            self.get_logger().info('      ros2 launch turn_on_wheeltec_robot wheeltec_lidar.launch.py')
    
    def periodic_check(self):
        """定期检查"""
        # 只检查最关键的变换
        critical_transforms = [('map', 'base_footprint')]
        
        for source, target in critical_transforms:
            try:
                self.tf_buffer.lookup_transform(
                    target, source, rclpy.time.Time(), timeout=rclpy.duration.Duration(seconds=0.5))
                self.get_logger().info(f'✅ 关键变换 {source}->{target} 正常')
            except Exception as e:
                self.get_logger().error(f'❌ 关键变换 {source}->{target} 失败: {str(e)}')
                self.get_logger().error('🚨 导航系统可能无法正常工作！')

def main(args=None):
    rclpy.init(args=args)
    
    node = TFStatusChecker()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('🛑 TF检查器被用户中断')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()





