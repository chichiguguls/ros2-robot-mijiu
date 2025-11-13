#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
WebSocket导航桥接节点
功能：
1. 连接到外部WebSocket服务器
2. 接收导航目标点（JSON格式）
3. 调用Nav2进行多点导航
4. 支持方向控制（前进、后退、左转、右转、停止）
"""

import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped, Twist
import json
import asyncio
import websockets
import threading
from typing import Optional
import os
import yaml
import subprocess
import signal


class WebSocketNavBridge(Node):
    """WebSocket导航桥接节点"""
    
    def __init__(self):
        super().__init__('ws_nav_bridge_node')
        
        # 声明参数
        self.declare_parameter('robot_id', '')
        self.declare_parameter('robot_id_config_file', '/home/wheeltec/wheeltec_ros2/src/turn_on_wheeltec_robot/config/robot_id.yaml')
        self.declare_parameter('websocket_server', 'ws://websocket.lovelyrobot.cn:8874')
        self.declare_parameter('reconnect_interval', 5.0)
        self.declare_parameter('frame_id', 'map')
        self.declare_parameter('linear_speed', 0.3)  # 前进/后退速度
        self.declare_parameter('angular_speed', 0.5)  # 左转/右转速度
        # robot_13 跟随控制参数
        self.declare_parameter('follow_script_path', '/home/wheeltec/wheeltec_ros2/src/start_uwb_and_usart.sh')
        
        # 读取机器人ID配置文件
        self.robot_id = self._load_robot_id()
        
        # 获取其他参数
        self.ws_server = self.get_parameter('websocket_server').value
        self.reconnect_interval = self.get_parameter('reconnect_interval').value
        self.frame_id = self.get_parameter('frame_id').value
        self.linear_speed = self.get_parameter('linear_speed').value
        self.angular_speed = self.get_parameter('angular_speed').value
        self.follow_script_path = self.get_parameter('follow_script_path').value
        
        # 构建完整的WebSocket URL
        # 注意：URL路径是 /webSocket/ (大写S)
        self.ws_url = f"{self.ws_server}/webSocket/{self.robot_id}"
        
        self.get_logger().info(f'机器人ID: {self.robot_id}')
        self.get_logger().info(f'WebSocket URL: {self.ws_url}')
        
        # 创建Nav2 action客户端
        self._action_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        
        # 创建速度控制发布者（用于方向控制）
        self._cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        
        # WebSocket相关
        self.websocket: Optional[websockets.WebSocketClientProtocol] = None
        self.ws_thread = None
        self.running = True
        
        # 导航状态
        self.is_navigating = False
        self.current_goal_handle = None
        
        # robot_13 跟随控制状态
        self.follow_mode = False  # True=跟随模式, False=遥控模式
        self.follow_process = None  # 跟随脚本进程
        
        # 启动WebSocket客户端线程
        self.start_websocket_client()
        
        self.get_logger().info('WebSocket导航桥接节点已启动')
        self.get_logger().info(f'🚶 支持robot_13跟随控制，脚本路径: {self.follow_script_path}')
    
    def _load_robot_id(self):
        """从配置文件加载机器人ID"""
        # 优先使用参数指定的ID
        robot_id_param = self.get_parameter('robot_id').value
        if robot_id_param:
            self.get_logger().info(f'使用参数指定的机器人ID: {robot_id_param}')
            return robot_id_param
        
        # 从配置文件读取
        config_file = self.get_parameter('robot_id_config_file').value
        
        # 尝试多个可能的路径
        possible_paths = [
            config_file,
            '/home/wheeltec/wheeltec_ros2/src/turn_on_wheeltec_robot/config/robot_id.yaml',
            os.path.expanduser('~/wheeltec_ros2/src/turn_on_wheeltec_robot/config/robot_id.yaml'),
            # Windows路径
            'D:/ros2机器人/wheeltec_ros2/src/turn_on_wheeltec_robot/config/robot_id.yaml',
        ]
        
        self.get_logger().info(f'正在查找机器人ID配置文件...')
        
        for path in possible_paths:
            self.get_logger().info(f'尝试路径: {path}')
            if os.path.exists(path):
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        config = yaml.safe_load(f)
                        robot_id = config.get('robot_config', {}).get('robot_id', '')
                        if robot_id:
                            self.get_logger().info(f'✅ 从配置文件加载机器人ID: {robot_id} (文件: {path})')
                            return robot_id
                        else:
                            self.get_logger().warn(f'配置文件中没有robot_id字段: {path}')
                except Exception as e:
                    self.get_logger().error(f'读取配置文件失败 {path}: {str(e)}')
            else:
                self.get_logger().debug(f'文件不存在: {path}')
        
        # 使用默认值
        default_id = '1_robot_8'
        self.get_logger().warn(f'⚠️ 未找到机器人ID配置文件，使用默认值: {default_id}')
        return default_id
    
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
                self.get_logger().error(f'WebSocket连接异常: {str(e)}')
                self.get_logger().info(f'{self.reconnect_interval}秒后重新连接...')
                asyncio.sleep(self.reconnect_interval)
    
    async def _websocket_client(self):
        """WebSocket客户端主循环"""
        try:
            self.get_logger().info(f'正在连接到 {self.ws_url}...')
            
            async with websockets.connect(
                self.ws_url,
                ping_interval=20,
                ping_timeout=10
            ) as websocket:
                self.websocket = websocket
                self.get_logger().info('✅ WebSocket连接成功！')
                
                # 发送连接确认消息
                await self._send_status('connected', '机器人已连接')
                
                # 持续接收消息
                async for message in websocket:
                    try:
                        await self._handle_message(message)
                    except Exception as e:
                        self.get_logger().error(f'处理消息时出错: {str(e)}')
                        await self._send_status('error', f'处理消息失败: {str(e)}')
                        
        except websockets.exceptions.WebSocketException as e:
            self.get_logger().error(f'WebSocket连接失败: {str(e)}')
        except Exception as e:
            self.get_logger().error(f'未知错误: {str(e)}')
        finally:
            self.websocket = None
            self.get_logger().warn('WebSocket连接已断开')
    
    async def _handle_message(self, message: str):
        """处理接收到的WebSocket消息"""
        self.get_logger().info(f'收到消息: {message}')
        
        try:
            data = json.loads(message)
            
            # ⭐ 优先检查 message_location 字段，区分不同功能
            message_location = data.get('message_location', '')
            
            if message_location == 'robot_13':
                # robot_13: 跟随控制功能
                self.get_logger().info('🚶 收到robot_13跟随控制消息')
                await self._handle_follow_control(data)
                return
            
            # robot_8 或无 message_location: 导航控制功能（原有逻辑）
            # 检查机器人ID是否匹配
            receiving_user_id = data.get('receivingUserId', '')
            if receiving_user_id and receiving_user_id != self.robot_id:
                self.get_logger().debug(f'消息不是发给本机器人的 (目标: {receiving_user_id}, 本机: {self.robot_id})')
                return
            
            # 获取控制类型 exerciseType
            # 支持字符串和数字两种格式
            exercise_type = data.get('exerciseType', 0)
            if isinstance(exercise_type, str):
                exercise_type = int(exercise_type)
            
            # 0: 单点移动, 1: 多点移动, 2: 前进, 3: 后退, 4: 向左, 5: 向右, 6: 停止
            if exercise_type == 0:
                # 单点导航
                await self._handle_single_point_navigation(data)
            elif exercise_type == 1:
                # 多点导航
                await self._handle_multi_point_navigation(data)
            elif exercise_type == 2:
                # 前进
                await self._handle_direction_control('forward')
            elif exercise_type == 3:
                # 后退
                await self._handle_direction_control('backward')
            elif exercise_type == 4:
                # 向左
                await self._handle_direction_control('left')
            elif exercise_type == 5:
                # 向右
                await self._handle_direction_control('right')
            elif exercise_type == 6:
                # 停止
                await self._handle_direction_control('stop')
            else:
                # 兼容旧版本消息格式
                msg_type = data.get('type', 'navigate')
                
                if msg_type == 'navigate':
                    # 导航命令
                    await self._handle_navigate_command(data)
                elif msg_type == 'cancel':
                    # 取消导航
                    await self._handle_cancel_command()
                elif msg_type == 'status':
                    # 状态查询
                    await self._send_current_status()
                else:
                    self.get_logger().warn(f'未知的消息类型: {msg_type}, exerciseType: {exercise_type}')
                    await self._send_status('error', f'未知的消息类型: {msg_type}')
                
        except json.JSONDecodeError as e:
            self.get_logger().error(f'JSON解析失败: {str(e)}')
            await self._send_status('error', f'JSON解析失败: {str(e)}')
    
    async def _handle_navigate_command(self, data: dict):
        """处理导航命令"""
        try:
            # 解析目标点
            if 'waypoints' in data:
                # 多点导航
                waypoints = data['waypoints']
                self.get_logger().info(f'收到多点导航任务，共 {len(waypoints)} 个点')
                await self._send_status('received', f'收到 {len(waypoints)} 个导航点')
                
                # 依次导航到每个点
                for i, waypoint in enumerate(waypoints):
                    self.get_logger().info(f'导航到第 {i+1}/{len(waypoints)} 个点')
                    success = await self._navigate_to_pose(waypoint)
                    
                    if not success:
                        await self._send_status('failed', f'导航到第 {i+1} 个点失败')
                        return
                
                await self._send_status('completed', '所有导航点已完成')
                
            elif 'pose' in data or ('x' in data and 'y' in data):
                # 单点导航
                pose_data = data.get('pose', data)
                self.get_logger().info(f'收到单点导航任务')
                await self._send_status('received', '收到导航点')
                
                success = await self._navigate_to_pose(pose_data)
                
                if success:
                    await self._send_status('completed', '导航完成')
                else:
                    await self._send_status('failed', '导航失败')
            else:
                await self._send_status('error', '无效的导航数据格式')
                
        except Exception as e:
            self.get_logger().error(f'处理导航命令时出错: {str(e)}')
            await self._send_status('error', f'处理导航命令失败: {str(e)}')
    
    async def _handle_cancel_command(self):
        """处理取消导航命令"""
        self.get_logger().info('收到取消导航命令')
        
        if self.current_goal_handle:
            try:
                await self.current_goal_handle.cancel_goal_async()
                self.is_navigating = False
                await self._send_status('cancelled', '导航已取消')
            except Exception as e:
                self.get_logger().error(f'取消导航失败: {str(e)}')
                await self._send_status('error', f'取消导航失败: {str(e)}')
        else:
            await self._send_status('info', '当前没有正在执行的导航任务')
    
    async def _navigate_to_pose(self, pose_data: dict) -> bool:
        """
        导航到指定位置
        
        Args:
            pose_data: 位姿数据，格式：
                {
                    "x": 1.0,
                    "y": 2.0,
                    "z": 0.0,  # 可选
                    "qx": 0.0,  # 可选
                    "qy": 0.0,  # 可选
                    "qz": 0.0,  # 可选
                    "qw": 1.0   # 可选
                }
        
        Returns:
            bool: 导航是否成功
        """
        # 等待action服务器
        if not self._action_client.wait_for_server(timeout_sec=5.0):
            self.get_logger().error('Nav2 action服务器不可用')
            return False
        
        # 构建目标位姿
        goal_msg = NavigateToPose.Goal()
        goal_msg.pose = PoseStamped()
        goal_msg.pose.header.frame_id = self.frame_id
        goal_msg.pose.header.stamp = self.get_clock().now().to_msg()
        
        # 设置位置
        goal_msg.pose.pose.position.x = float(pose_data.get('x', 0.0))
        goal_msg.pose.pose.position.y = float(pose_data.get('y', 0.0))
        goal_msg.pose.pose.position.z = float(pose_data.get('z', 0.0))
        
        # 设置方向（四元数）
        goal_msg.pose.pose.orientation.x = float(pose_data.get('qx', 0.0))
        goal_msg.pose.pose.orientation.y = float(pose_data.get('qy', 0.0))
        goal_msg.pose.pose.orientation.z = float(pose_data.get('qz', 0.0))
        goal_msg.pose.pose.orientation.w = float(pose_data.get('qw', 1.0))
        
        self.get_logger().info(
            f'发送导航目标: x={goal_msg.pose.pose.position.x:.2f}, '
            f'y={goal_msg.pose.pose.position.y:.2f}'
        )
        
        # 发送目标
        self.is_navigating = True
        send_goal_future = self._action_client.send_goal_async(
            goal_msg,
            feedback_callback=self._feedback_callback
        )
        
        # 等待目标被接受
        goal_handle = await self._wait_for_future(send_goal_future)
        
        if not goal_handle.accepted:
            self.get_logger().error('导航目标被拒绝')
            self.is_navigating = False
            return False
        
        self.current_goal_handle = goal_handle
        self.get_logger().info('导航目标已接受，开始导航...')
        await self._send_status('navigating', '正在导航中...')
        
        # 等待导航完成
        result_future = goal_handle.get_result_async()
        result = await self._wait_for_future(result_future)
        
        self.is_navigating = False
        self.current_goal_handle = None
        
        # 检查结果
        if result.status == 4:  # SUCCEEDED
            self.get_logger().info('✅ 导航成功！')
            return True
        else:
            self.get_logger().warn(f'❌ 导航失败，状态码: {result.status}')
            return False
    
    def _feedback_callback(self, feedback_msg):
        """导航反馈回调"""
        feedback = feedback_msg.feedback
        # 可以在这里处理导航反馈，例如当前位置、剩余距离等
        # self.get_logger().info(f'导航反馈: {feedback}')
        pass
    
    async def _wait_for_future(self, future):
        """等待ROS2 future完成"""
        loop = asyncio.get_event_loop()
        
        while not future.done():
            await asyncio.sleep(0.1)
            # 让ROS2有机会处理回调
            rclpy.spin_once(self, timeout_sec=0)
        
        return future.result()
    
    async def _send_status(self, status: str, message: str):
        """发送状态消息到WebSocket服务器"""
        if self.websocket:
            try:
                status_msg = json.dumps({
                    'type': 'status',
                    'robot_id': self.robot_id,
                    'status': status,
                    'message': message,
                    'timestamp': self.get_clock().now().to_msg().sec
                }, ensure_ascii=False)
                
                await self.websocket.send(status_msg)
                self.get_logger().debug(f'发送状态: {status} - {message}')
            except Exception as e:
                self.get_logger().error(f'发送状态消息失败: {str(e)}')
    
    async def _send_current_status(self):
        """发送当前状态"""
        status = 'navigating' if self.is_navigating else 'idle'
        message = '正在导航中' if self.is_navigating else '空闲'
        await self._send_status(status, message)
    
    async def _handle_single_point_navigation(self, data: dict):
        """处理单点导航（exerciseType=0）"""
        self.get_logger().info('收到单点导航任务')
        
        # 从message数组中获取坐标点
        message_list = data.get('message', [])
        if not message_list or len(message_list) == 0:
            await self._send_status('error', '单点导航缺少坐标数据')
            return
        
        # 取第一个点
        point = message_list[0]
        await self._send_status('received', '收到单点导航任务')
        
        success = await self._navigate_to_pose(point)
        
        if success:
            await self._send_status('completed', '单点导航完成')
        else:
            await self._send_status('failed', '单点导航失败')
    
    async def _handle_multi_point_navigation(self, data: dict):
        """处理多点导航（exerciseType=1）"""
        # 从message数组中获取所有坐标点
        waypoints = data.get('message', [])
        
        if not waypoints or len(waypoints) == 0:
            await self._send_status('error', '多点导航缺少坐标数据')
            return
        
        self.get_logger().info(f'收到多点导航任务，共 {len(waypoints)} 个点')
        await self._send_status('received', f'收到 {len(waypoints)} 个导航点')
        
        # 依次导航到每个点
        for i, waypoint in enumerate(waypoints):
            self.get_logger().info(f'导航到第 {i+1}/{len(waypoints)} 个点: ({waypoint.get("x")}, {waypoint.get("y")})')
            success = await self._navigate_to_pose(waypoint)
            
            if not success:
                await self._send_status('failed', f'导航到第 {i+1} 个点失败')
                return
        
        await self._send_status('completed', '所有导航点已完成')
    
    async def _handle_direction_control(self, direction: str):
        """
        处理方向控制命令
        direction: 'forward', 'backward', 'left', 'right', 'stop'
        """
        self.get_logger().info(f'收到方向控制命令: {direction}')
        
        twist = Twist()
        
        if direction == 'forward':
            # 前进
            twist.linear.x = self.linear_speed
            twist.angular.z = 0.0
            await self._send_status('moving', '前进中...')
        elif direction == 'backward':
            # 后退
            twist.linear.x = -self.linear_speed
            twist.angular.z = 0.0
            await self._send_status('moving', '后退中...')
        elif direction == 'left':
            # 向左转
            twist.linear.x = 0.0
            twist.angular.z = self.angular_speed
            await self._send_status('moving', '左转中...')
        elif direction == 'right':
            # 向右转
            twist.linear.x = 0.0
            twist.angular.z = -self.angular_speed
            await self._send_status('moving', '右转中...')
        elif direction == 'stop':
            # 停止
            twist.linear.x = 0.0
            twist.angular.z = 0.0
            await self._send_status('stopped', '已停止')
        else:
            self.get_logger().warn(f'未知的方向控制命令: {direction}')
            return
        
        # 发布速度命令
        self._cmd_vel_pub.publish(twist)
        self.get_logger().info(f'发布速度命令: linear.x={twist.linear.x}, angular.z={twist.angular.z}')
    
    # ==================== robot_13 跟随控制功能 ====================
    
    async def _handle_follow_control(self, data: dict):
        """处理robot_13跟随控制命令"""
        # 获取 flag 和 flagType
        flag = data.get('flag', None)
        flag_type = data.get('flagType', '0')
        if isinstance(flag_type, int):
            flag_type = str(flag_type)
        
        self.get_logger().info(f'🎯 robot_13控制: flag={flag}, flagType={flag_type}')
        
        # 判断逻辑：
        # flag=false → 停止跟随（无论flagType是什么）
        # flag=true + flagType="1" → 启动跟随
        # flag=true + flagType="0" → 遥控模式（不启动跟随）
        
        if flag is False or flag == 'false' or flag == False:
            # flag=false: 停止跟随
            self.get_logger().info('🛑 flag=false，停止跟随')
            await self._handle_remote_control_mode()
        elif flag is True or flag == 'true' or flag == True:
            # flag=true: 检查 flagType
            if flag_type == '1':
                # flagType=1: 跟随模式
                self.get_logger().info('🚶 flag=true + flagType=1，启动跟随')
                await self._handle_follow_mode()
            elif flag_type == '0':
                # flagType=0: 遥控模式（不启动跟随）
                self.get_logger().info('🎮 flag=true + flagType=0，遥控模式（不启动跟随）')
                # 如果当前在跟随模式，停止它
                if self.follow_mode:
                    await self._stop_follow_mode()
                self._stop_robot()
                await self._send_status('remote_control', 'robot_13遥控模式')
            else:
                self.get_logger().warn(f'⚠️ 未知的flagType: {flag_type}')
                await self._send_status('error', f'未知的flagType: {flag_type}')
        else:
            # flag 为 None 或其他值，使用 flagType 判断（兼容旧版本）
            self.get_logger().info(f'🔄 使用flagType判断: {flag_type}')
            if flag_type == '0':
                await self._handle_remote_control_mode()
            elif flag_type == '1':
                await self._handle_follow_mode()
            else:
                self.get_logger().warn(f'⚠️ 未知的flagType: {flag_type}')
                await self._send_status('error', f'未知的flagType: {flag_type}')
    
    async def _handle_remote_control_mode(self):
        """处理遥控模式（flagType=0）"""
        self.get_logger().info('🎮 切换到遥控模式')
        
        # 如果当前是跟随模式，先停止跟随
        if self.follow_mode:
            await self._stop_follow_mode()
        
        # 遥控模式下，停止机器人
        self._stop_robot()
        
        self.follow_mode = False
        await self._send_status('remote_control', 'robot_13已切换到遥控模式')
    
    async def _handle_follow_mode(self):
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
            await self._send_status('following', 'robot_13 UWB跟随模式已启动')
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
    
    # ==================== 节点销毁 ====================
    
    def destroy_node(self):
        """节点销毁"""
        self.get_logger().info('正在关闭WebSocket导航桥接节点...')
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
    
    node = WebSocketNavBridge()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

