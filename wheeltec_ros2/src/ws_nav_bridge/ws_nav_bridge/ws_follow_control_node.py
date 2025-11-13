#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
WebSocket跟随控制节点 (robot_13)
功能：
1. 连接到外部WebSocket服务器（robot_13频道）
2. 接收跟随控制命令（flagType: 0=遥控, 1=跟随）
3. flagType=1时，调用UWB跟随脚本启动跟随功能
4. flagType=0时，停止跟随并切换到遥控模式
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import json
import asyncio
import websockets
import threading
from typing import Optional
import os
import subprocess
import signal

class WebSocketFollowControl(Node):
    """WebSocket跟随控制节点"""
    
    def __init__(self):
        super().__init__('ws_follow_control_node')
        
        # 声明参数
        self.declare_parameter('robot_id', 'robot_13')  # 默认为robot_13
        self.declare_parameter('websocket_server', 'ws://websocket.lovelyrobot.cn:8874')
        self.declare_parameter('reconnect_interval', 5.0)
        self.declare_parameter('follow_script_path', '/home/wheeltec/wheeltec_ros2/start_uwb_and_usart.sh')
        self.declare_parameter('linear_speed', 0.3)  # 遥控模式的速度
        self.declare_parameter('angular_speed', 0.5)
        
        # 获取参数
        self.robot_id = self.get_parameter('robot_id').value
        self.ws_server = self.get_parameter('websocket_server').value
        self.reconnect_interval = self.get_parameter('reconnect_interval').value
        self.follow_script_path = self.get_parameter('follow_script_path').value
        self.linear_speed = self.get_parameter('linear_speed').value
        self.angular_speed = self.get_parameter('angular_speed').value
        
        # 构建WebSocket URL（使用robot_13）
        self.ws_url = f"{self.ws_server}/webSocket/{self.robot_id}"
        
        self.get_logger().info(f'🤖 跟随控制机器人ID: {self.robot_id}')
        self.get_logger().info(f'🔗 WebSocket URL: {self.ws_url}')
        self.get_logger().info(f'📜 跟随脚本路径: {self.follow_script_path}')
        
        # 创建速度控制发布者（用于遥控模式）
        self._cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        
        # WebSocket相关
        self.websocket: Optional[websockets.WebSocketClientProtocol] = None
        self.ws_thread = None
        self.running = True
        
        # 跟随模式状态
        self.follow_mode = False  # True=跟随模式, False=遥控模式
        self.follow_process = None  # 跟随脚本进程
        
        # 启动WebSocket客户端线程
        self.start_websocket_client()
        
        self.get_logger().info('✅ WebSocket跟随控制节点已启动')
    
    def start_websocket_client(self):
        """启动WebSocket客户端线程"""
        self.ws_thread = threading.Thread(target=self._run_websocket_loop, daemon=True)
        self.ws_thread.start()
    
    def _run_websocket_loop(self):
        """在独立线程中运行WebSocket事件循环"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        while self.running:
            try:
                loop.run_until_complete(self._websocket_client())
            except Exception as e:
                self.get_logger().error(f'❌ WebSocket连接异常: {str(e)}')
                self.get_logger().info(f'⏳ {self.reconnect_interval}秒后重新连接...')
                import time
                time.sleep(self.reconnect_interval)
    
    async def _websocket_client(self):
        """WebSocket客户端主循环"""
        try:
            self.get_logger().info(f'🔄 正在连接到 {self.ws_url}...')
            
            async with websockets.connect(
                self.ws_url,
                ping_interval=20,
                ping_timeout=10
            ) as websocket:
                self.websocket = websocket
                self.get_logger().info('✅ WebSocket连接成功！')
                
                # 发送连接确认消息
                await self._send_status('connected', '跟随控制节点已连接')
                
                # 持续接收消息
                async for message in websocket:
                    try:
                        await self._handle_message(message)
                    except Exception as e:
                        self.get_logger().error(f'❌ 处理消息时出错: {str(e)}')
                        await self._send_status('error', f'处理消息失败: {str(e)}')
                        
        except websockets.exceptions.WebSocketException as e:
            self.get_logger().error(f'❌ WebSocket连接失败: {str(e)}')
        except Exception as e:
            self.get_logger().error(f'❌ 未知错误: {str(e)}')
        finally:
            self.websocket = None
            self.get_logger().warn('⚠️ WebSocket连接已断开')
    
    async def _handle_message(self, message: str):
        """处理接收到的WebSocket消息"""
        self.get_logger().info(f'📨 收到消息: {message}')
        
        try:
            data = json.loads(message)
            
            # 检查消息来源
            message_location = data.get('message_location', '')
            if message_location != 'robot_13':
                self.get_logger().debug(f'⏭️ 消息不是发给robot_13的 (来源: {message_location})')
                return
            
            # 检查目标机器人ID
            receiving_user_id = data.get('receivingUserId', '')
            if not receiving_user_id:
                self.get_logger().warn('⚠️ 消息缺少receivingUserId字段')
                return
            
            # 获取控制标志类型
            flag_type = data.get('flagType', '0')
            if isinstance(flag_type, int):
                flag_type = str(flag_type)
            
            self.get_logger().info(f'🎯 目标ID: {receiving_user_id}, 控制类型: {flag_type}')
            
            # 处理控制命令
            if flag_type == '0':
                # 遥控模式
                await self._handle_remote_control_mode(data)
            elif flag_type == '1':
                # 跟随模式
                await self._handle_follow_mode(data)
            else:
                self.get_logger().warn(f'⚠️ 未知的控制类型: {flag_type}')
                await self._send_status('error', f'未知的控制类型: {flag_type}')
                
        except json.JSONDecodeError as e:
            self.get_logger().error(f'❌ JSON解析失败: {str(e)}')
            await self._send_status('error', f'JSON解析失败: {str(e)}')
    
    async def _handle_remote_control_mode(self, data: dict):
        """处理遥控模式（flagType=0）"""
        self.get_logger().info('🎮 切换到遥控模式')
        
        # 如果当前是跟随模式，先停止跟随
        if self.follow_mode:
            await self._stop_follow_mode()
        
        # 遥控模式下，可以发送速度控制命令
        # 这里可以根据data中的其他字段（如方向键）来控制机器人
        # 暂时停止机器人
        self._stop_robot()
        
        self.follow_mode = False
        await self._send_status('remote_control', '已切换到遥控模式')
    
    async def _handle_follow_mode(self, data: dict):
        """处理跟随模式（flagType=1）"""
        self.get_logger().info('🚶 切换到跟随模式')
        
        # 如果已经在跟随模式，直接返回
        if self.follow_mode and self.follow_process and self.follow_process.poll() is None:
            self.get_logger().info('ℹ️ 跟随模式已经在运行')
            await self._send_status('following', '跟随模式已经在运行')
            return
        
        # 停止机器人（让跟随脚本接管）
        self._stop_robot()
        
        # 启动跟随脚本
        success = await self._start_follow_script()
        
        if success:
            self.follow_mode = True
            await self._send_status('following', 'UWB跟随模式已启动')
        else:
            await self._send_status('error', '启动跟随模式失败')
    
    async def _start_follow_script(self) -> bool:
        """启动UWB跟随脚本"""
        try:
            # 检查脚本文件是否存在
            if not os.path.exists(self.follow_script_path):
                self.get_logger().error(f'❌ 跟随脚本不存在: {self.follow_script_path}')
                return False
            
            # 确保脚本有执行权限
            os.chmod(self.follow_script_path, 0o755)
            
            self.get_logger().info(f'🚀 启动跟随脚本: {self.follow_script_path}')
            
            # 启动脚本（在后台运行）
            self.follow_process = subprocess.Popen(
                [self.follow_script_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                start_new_session=True  # 创建新进程组
            )
            
            # 等待一小段时间，检查进程是否正常启动
            await asyncio.sleep(2)
            
            if self.follow_process.poll() is None:
                self.get_logger().info('✅ 跟随脚本启动成功')
                return True
            else:
                stdout, stderr = self.follow_process.communicate()
                self.get_logger().error(f'❌ 跟随脚本启动失败')
                if stdout:
                    self.get_logger().error(f'stdout: {stdout.decode()}')
                if stderr:
                    self.get_logger().error(f'stderr: {stderr.decode()}')
                return False
                
        except Exception as e:
            self.get_logger().error(f'❌ 启动跟随脚本时出错: {str(e)}')
            return False
    
    async def _stop_follow_mode(self):
        """停止跟随模式"""
        self.get_logger().info('🛑 停止跟随模式')
        
        if self.follow_process:
            try:
                # 发送停止命令到脚本
                stop_script = self.follow_script_path.replace('.sh', '') + ' stop'
                subprocess.run(
                    [self.follow_script_path, 'stop'],
                    timeout=5
                )
                
                # 等待进程结束
                await asyncio.sleep(1)
                
                # 如果进程还在运行，强制结束
                if self.follow_process.poll() is None:
                    self.get_logger().warn('⚠️ 跟随进程未正常结束，强制终止...')
                    os.killpg(os.getpgid(self.follow_process.pid), signal.SIGTERM)
                    await asyncio.sleep(1)
                    
                    # 如果还在运行，使用SIGKILL
                    if self.follow_process.poll() is None:
                        os.killpg(os.getpgid(self.follow_process.pid), signal.SIGKILL)
                
                self.get_logger().info('✅ 跟随模式已停止')
                
            except Exception as e:
                self.get_logger().error(f'❌ 停止跟随模式时出错: {str(e)}')
            finally:
                self.follow_process = None
        
        self.follow_mode = False
    
    def _stop_robot(self):
        """停止机器人移动"""
        twist = Twist()
        twist.linear.x = 0.0
        twist.angular.z = 0.0
        self._cmd_vel_pub.publish(twist)
        self.get_logger().info('🛑 机器人已停止')
    
    async def _send_status(self, status: str, message: str):
        """发送状态消息到WebSocket服务器"""
        if self.websocket:
            try:
                status_msg = json.dumps({
                    'type': 'status',
                    'robot_id': self.robot_id,
                    'message_location': 'robot_13',
                    'status': status,
                    'message': message,
                    'flagType': '1' if self.follow_mode else '0',
                    'timestamp': self.get_clock().now().to_msg().sec
                }, ensure_ascii=False)
                
                await self.websocket.send(status_msg)
                self.get_logger().debug(f'📤 发送状态: {status} - {message}')
            except Exception as e:
                self.get_logger().error(f'❌ 发送状态消息失败: {str(e)}')
    
    def destroy_node(self):
        """节点销毁"""
        self.get_logger().info('🔧 正在关闭WebSocket跟随控制节点...')
        self.running = False
        
        # 停止跟随模式
        if self.follow_mode:
            import asyncio
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self._stop_follow_mode())
        
        # 停止机器人
        self._stop_robot()
        
        if self.ws_thread:
            self.ws_thread.join(timeout=2.0)
        
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    
    node = WebSocketFollowControl()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()



