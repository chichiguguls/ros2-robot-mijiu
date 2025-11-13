#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from std_srvs.srv import Trigger
import requests
import os
import subprocess
import tempfile


class SimpleMapUploaderNode(Node):
    """
    ROS2节点：简化版地图上传器，直接上传PGM文件或使用ImageMagick转换
    """
    
    def __init__(self):
        super().__init__('simple_map_uploader_node')
        
        # 声明参数
        self.declare_parameter('server_url', 'http://192.168.1.7:8877/rob/robController/convertPgmToPng')
        self.declare_parameter('robot_no', '29')
        self.declare_parameter('map_file_path', '/home/wheeltec/wheeltec_ros2/src/wheeltec_robot_nav2/map/WHEELTEC.pgm')
        self.declare_parameter('yaml_file_path', '/home/wheeltec/wheeltec_ros2/src/wheeltec_robot_nav2/map/WHEELTEC.yaml')
        self.declare_parameter('upload_interval', 30.0)  # 上传间隔时间（秒）
        self.declare_parameter('convert_to_png', False)   # 是否转换为PNG
        
        # 获取参数值
        self.server_url = self.get_parameter('server_url').get_parameter_value().string_value
        self.robot_no = self.get_parameter('robot_no').get_parameter_value().string_value
        self.map_file_path = self.get_parameter('map_file_path').get_parameter_value().string_value
        self.yaml_file_path = self.get_parameter('yaml_file_path').get_parameter_value().string_value
        self.upload_interval = self.get_parameter('upload_interval').get_parameter_value().double_value
        self.convert_to_png = self.get_parameter('convert_to_png').get_parameter_value().bool_value
        
        self.get_logger().info(f'简化版地图上传节点已启动')
        self.get_logger().info(f'服务器URL: {self.server_url}')
        self.get_logger().info(f'机器人ID: {self.robot_no}')
        self.get_logger().info(f'PGM文件路径: {self.map_file_path}')
        self.get_logger().info(f'YAML文件路径: {self.yaml_file_path}')
        self.get_logger().info(f'转换为PNG: {self.convert_to_png}')
        
        # 创建服务，用于手动触发上传
        self.create_service(Trigger, 'upload_map', self.upload_map_callback)
        
        # 创建定时器，定期上传地图
        self.timer = self.create_timer(self.upload_interval, self.timer_callback)
        
        # 创建发布者，发布上传状态
        self.status_publisher = self.create_publisher(String, 'map_upload_status', 10)
        
    def convert_pgm_to_png_imagemagick(self, pgm_file_path):
        """
        使用ImageMagick将PGM文件转换为PNG文件
        
        Args:
            pgm_file_path (str): PGM文件路径
            
        Returns:
            str: PNG文件路径，如果转换失败返回None
        """
        try:
            # 检查PGM文件是否存在
            if not os.path.exists(pgm_file_path):
                self.get_logger().error(f'PGM文件不存在: {pgm_file_path}')
                return None
            
            # 创建临时PNG文件
            temp_dir = tempfile.gettempdir()
            png_file_path = os.path.join(temp_dir, f'map_{self.robot_no}.png')
            
            # 使用convert命令转换
            cmd = ['convert', pgm_file_path, png_file_path]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0 and os.path.exists(png_file_path):
                self.get_logger().info(f'成功转换PGM到PNG: {png_file_path}')
                return png_file_path
            else:
                self.get_logger().error(f'ImageMagick转换失败: {result.stderr}')
                return None
                
        except subprocess.TimeoutExpired:
            self.get_logger().error('ImageMagick转换超时')
            return None
        except FileNotFoundError:
            self.get_logger().error('未找到ImageMagick convert命令，请安装ImageMagick')
            return None
        except Exception as e:
            self.get_logger().error(f'转换PGM到PNG失败: {str(e)}')
            return None
    
    def convert_pgm_to_png_python(self, pgm_file_path):
        """
        使用纯Python将PGM文件转换为PNG文件（简单实现）
        
        Args:
            pgm_file_path (str): PGM文件路径
            
        Returns:
            str: PNG文件路径，如果转换失败返回None
        """
        try:
            # 检查PGM文件是否存在
            if not os.path.exists(pgm_file_path):
                self.get_logger().error(f'PGM文件不存在: {pgm_file_path}')
                return None
            
            # 对于简化版本，我们可以直接复制文件并重命名
            temp_dir = tempfile.gettempdir()
            png_file_path = os.path.join(temp_dir, f'map_{self.robot_no}.png')
            
            # 简单复制文件（实际项目中建议使用PIL或其他图像库）
            with open(pgm_file_path, 'rb') as src, open(png_file_path, 'wb') as dst:
                dst.write(src.read())
            
            self.get_logger().info(f'文件复制完成: {png_file_path}')
            return png_file_path
            
        except Exception as e:
            self.get_logger().error(f'文件复制失败: {str(e)}')
            return None
    
    def upload_files_to_server(self, pgm_file_path, yaml_file_path):
        """
        同时上传PGM和YAML文件到Java服务器
        
        Args:
            pgm_file_path (str): PGM文件路径
            yaml_file_path (str): YAML文件路径
            
        Returns:
            bool: 上传是否成功
        """
        try:
            # 检查PGM文件是否存在
            if not os.path.exists(pgm_file_path):
                self.get_logger().error(f'PGM文件不存在: {pgm_file_path}')
                return False
            
            # 检查YAML文件是否存在
            if not os.path.exists(yaml_file_path):
                self.get_logger().error(f'YAML文件不存在: {yaml_file_path}')
                return False
            
            # 确定PGM文件的MIME类型和文件名
            if pgm_file_path.lower().endswith('.png'):
                pgm_mime_type = 'image/png'
                pgm_filename = 'map.png'
            elif pgm_file_path.lower().endswith('.pgm'):
                pgm_mime_type = 'image/x-portable-graymap'
                pgm_filename = 'map.pgm'
            else:
                pgm_mime_type = 'application/octet-stream'
                pgm_filename = os.path.basename(pgm_file_path)
            
            # 准备form-data - 同时上传PGM和YAML文件
            files = {
                'file': (pgm_filename, open(pgm_file_path, 'rb'), pgm_mime_type),
                'pgmFile': (os.path.basename(pgm_file_path), open(pgm_file_path, 'rb'), 'image/x-portable-graymap'),
                'yamlFile': (os.path.basename(yaml_file_path), open(yaml_file_path, 'rb'), 'application/x-yaml')
            }
            
            data = {
                'robotNo': self.robot_no
            }
            
            self.get_logger().info(f'开始上传文件到服务器: {self.server_url}')
            self.get_logger().info(f'机器人ID: {self.robot_no}')
            self.get_logger().info(f'PGM文件: {pgm_filename}')
            self.get_logger().info(f'YAML文件: {os.path.basename(yaml_file_path)}')
            
            # 发送POST请求
            response = requests.post(
                self.server_url,
                files=files,
                data=data,
                timeout=30
            )
            
            # 关闭所有文件
            for file_obj in files.values():
                file_obj[1].close()
            
            # 检查响应
            if response.status_code == 200:
                self.get_logger().info(f'文件上传成功！响应: {response.text}')
                return True
            else:
                self.get_logger().error(f'文件上传失败！状态码: {response.status_code}, 响应: {response.text}')
                return False
                
        except requests.exceptions.RequestException as e:
            self.get_logger().error(f'网络请求异常: {str(e)}')
            return False
        except Exception as e:
            self.get_logger().error(f'上传文件时发生异常: {str(e)}')
            return False
    
    def upload_map_process(self):
        """
        执行完整的地图上传流程
        
        Returns:
            bool: 上传流程是否成功
        """
        try:
            pgm_file_to_upload = self.map_file_path
            temp_file_created = False
            
            # 如果需要转换为PNG
            if self.convert_to_png and self.map_file_path.lower().endswith('.pgm'):
                # 首先尝试使用ImageMagick
                png_file_path = self.convert_pgm_to_png_imagemagick(self.map_file_path)
                
                # 如果ImageMagick失败，使用Python方法（简单复制）
                if png_file_path is None:
                    self.get_logger().warning('ImageMagick转换失败，使用简单复制方法')
                    png_file_path = self.convert_pgm_to_png_python(self.map_file_path)
                
                if png_file_path is not None:
                    pgm_file_to_upload = png_file_path
                    temp_file_created = True
                else:
                    self.get_logger().warning('PNG转换失败，直接上传PGM文件')
            
            # 同时上传PGM和YAML文件
            success = self.upload_files_to_server(pgm_file_to_upload, self.yaml_file_path)
            
            # 清理临时文件
            if temp_file_created and pgm_file_to_upload != self.map_file_path:
                try:
                    if os.path.exists(pgm_file_to_upload):
                        os.remove(pgm_file_to_upload)
                        self.get_logger().info(f'已清理临时文件: {pgm_file_to_upload}')
                except Exception as e:
                    self.get_logger().warning(f'清理临时文件失败: {str(e)}')
            
            return success
            
        except Exception as e:
            self.get_logger().error(f'地图上传流程异常: {str(e)}')
            return False
    
    def upload_map_callback(self, request, response):
        """
        服务回调函数：手动触发地图上传
        """
        self.get_logger().info('收到手动上传地图请求')
        
        success = self.upload_map_process()
        
        if success:
            response.success = True
            response.message = 'Map uploaded successfully'
            self.get_logger().info('手动上传地图成功')
        else:
            response.success = False
            response.message = 'Map upload failed'
            self.get_logger().error('手动上传地图失败')
        
        # 发布状态消息
        status_msg = String()
        status_msg.data = response.message
        self.status_publisher.publish(status_msg)
        
        return response
    
    def timer_callback(self):
        """
        定时器回调函数：定期上传地图
        """
        self.get_logger().info('定时上传地图触发')
        
        success = self.upload_map_process()
        
        # 发布状态消息
        status_msg = String()
        if success:
            status_msg.data = 'Scheduled map upload successful'
            self.get_logger().info('定时上传地图成功')
        else:
            status_msg.data = 'Scheduled map upload failed'
            self.get_logger().error('定时上传地图失败')
        
        self.status_publisher.publish(status_msg)


def main(args=None):
    """
    主函数
    """
    rclpy.init(args=args)
    
    try:
        node = SimpleMapUploaderNode()
        
        # 启动时执行一次上传
        node.get_logger().info('启动时执行初始地图上传')
        node.upload_map_process()
        
        rclpy.spin(node)
        
    except KeyboardInterrupt:
        pass
    finally:
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
