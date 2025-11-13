# adapters/ros2_client.py
from typing import Any, Callable, Dict, Optional, Type

import rclpy
import logging,asyncio
from rclpy.node import Node
from rclpy.task import Future
from rclpy.action import ActionClient
from geometry_msgs.msg import Twist
from std_msgs.msg import String
from adapters.mqtt_client import MQTTClient
from datetime import datetime
# from app.main import mqtt  # 确保 mqtt_client 全局可用
from app import mqtt_cfg, robot_id

logger = logging.getLogger(__name__)

class ROS2Bridge(Node):
    """
    通用 ROS2 适配层：
    - 多 publisher/subscription 缓存与复用
    - 便捷发布（含 cmd_vel 辅助）
    - 服务 client（异步）
    - 动作 Action client（异步）
    - 最近一帧消息缓存，便于 pull 型查询
    """
    def __init__(self, mqtt: MQTTClient, default_cmd_topic: str = "/cmd_vel", loop=None):
        super().__init__("ros2_bridge")
        self.default_cmd_topic = default_cmd_topic

        self.mqtt = mqtt

        self._publishers_ros: Dict[str, Any] = {}
        self._subscriptions_ros: Dict[str, Any] = {}
        self._last_msgs: Dict[str, Any] = {}

        self._service_clients: Dict[str, Any] = {}
        self._action_clients: Dict[str, ActionClient] = {}
        self._timers: list[Any] = []
        self.loop = loop or asyncio.get_event_loop()   # 保存主 asyncio loop

    # ---------- Publisher ----------

    def ensure_publisher(self, topic: str, msg_type: Type, qos: int = 10):
        """懒创建 Publisher，并缓存。"""
        pub = self._publishers_ros.get(topic)
        
        if pub is None:
            pub = self.create_publisher(msg_type, topic, qos)
            self._publishers_ros[topic] = pub
            self.get_logger().info(f"[ROS2Bridge] Publisher created: {topic} ({msg_type.__name__})")
        return pub

    def publish_msg(self, topic: str, msg: Any):
        """发布一条已构造好的消息。"""
        pub = self._publishers_ros.get(topic)
        pub = self.ensure_publisher(topic, String, qos=10)
        if pub is None:
            raise RuntimeError(f"No publisher for topic '{topic}'. Call ensure_publisher() first.")
        pub.publish(msg)

    def publish_cmd(self, linear: float = 0.0, angular: float = 0.0, topic: Optional[str] = None):
        """
        便捷：发布底盘速度（不属于业务，仅为通用底层能力，供 move/follow 等任务复用）
        """
        topic = topic or self.default_cmd_topic
        pub = self.ensure_publisher(topic, Twist, qos=10)

        twist = Twist()
        twist.linear.x = float(linear)
        twist.angular.z = float(angular)
        pub.publish(twist)
        self.get_logger().info(f"[ROS2Bridge] cmd_vel -> {topic}: linear={linear}, angular={angular}")

    # ---------- Subscription ----------

    def ensure_subscription(
        self,
        topic: str,
        msg_type: Type,
        callback: Optional[Callable[[Any], None]] = None,
        qos: int = 10,
        cache_last: bool = True,
    ):
        """
        懒创建 Subscription，并可选地缓存最近一帧消息。
        callback 原型： def on_msg(msg): ...
        """
        if topic in self._subscriptions_ros:
            return self._subscriptions_ros[topic]

        def _wrapper(msg):
            if cache_last:
                self._last_msgs[topic] = msg
            if callback:
                callback(msg)

        sub = self.create_subscription(msg_type, topic, _wrapper, qos)
        self._subscriptions_ros[topic] = sub
        self.get_logger().info(f"[ROS2Bridge] Subscribed: {topic} ({msg_type.__name__})")
        return sub

    def bridge_voice_to_mqtt(self,words_topic,flag_topic):
        """订阅 ROS2 /voice_words + /voice_flag，并转发到 MQTT（完整句子时才发）"""
        self._voice_buffer = None

        def on_voice_words(msg: String):
            # 缓存最近一次识别文本
            self._voice_buffer = msg.data
            logger.debug(f"[ROS2Bridge] /voice_words -> {self._voice_buffer}")

        def on_voice_flag(msg: String):
            # 识别完成时才触发发送
            if msg.data == "voice_detected" and self._voice_buffer:
                if self.mqtt and self.mqtt._connected:
                    payload = {"robotId": robot_id, "msg": self._voice_buffer}
                    topic = mqtt_cfg["task_msg_topic"]
                    # 在主 asyncio loop 里调度 publish
                    asyncio.run_coroutine_threadsafe(
                        self.mqtt.publish(topic, payload),
                        self.loop   # 这里的 loop 要在 __init__ 里保存
                    )
                    now = datetime.now().strftime("%H:%M:%S")  # 格式到时分秒
                    logger.info(f"[{now}][ROS2Bridge] 已转发到MQTT: {payload},所在的topic:{topic}")
                self._voice_buffer = None

        # 懒加载订阅
        self.ensure_subscription(words_topic, String, on_voice_words, qos=10)
        self.ensure_subscription(flag_topic, String, on_voice_flag, qos=10)

    # ---------- Timers ----------

    def add_timer(self, period_sec: float, cb: Callable[[], None]):
        """创建并保存一个计时器。"""
        t = self.create_timer(period_sec, cb)
        self._timers.append(t)
        return t

    # ---------- Services ----------

    def ensure_service_client(self, service_name: str, srv_type: Type, wait_timeout_sec: float = 2.0):
        """懒创建 Service Client，并等待可用（超时仅告警不抛错）。"""
        cli = self._service_clients.get(service_name)
        if cli is None:
            cli = self.create_client(srv_type, service_name)
            self._service_clients[service_name] = cli
            if not cli.wait_for_service(timeout_sec=wait_timeout_sec):
                self.get_logger().warn(f"[ROS2Bridge] Service not available yet: {service_name}")
        return cli

    def call_service_async(self, service_name: str, srv_type: Type, request: Any) -> Future:
        """
        异步调用服务。返回 rclpy.task.Future。
        注意：本节点已在独立线程 spin，future 会由 ROS2 线程驱动完成，
        业务侧可在 asyncio 里轮询/回调处理结果。
        """
        cli = self.ensure_service_client(service_name, srv_type)
        return cli.call_async(request)

    # ---------- Actions ----------

    def ensure_action_client(self, action_name: str, action_type: Type) -> ActionClient:
        key = f"{action_name}::{action_type.__name__}"
        client = self._action_clients.get(key)
        if client is None:
            client = ActionClient(self, action_type, action_name)
            self._action_clients[key] = client
            self.get_logger().info(f"[ROS2Bridge] ActionClient created: {action_name} ({action_type.__name__})")
        return client

    async def send_action_goal(self, action_name: str, action_type: Type, goal_msg: Any, feedback_cb=None):
        """
        异步发送动作目标，返回 (goal_handle, result_future)。
        在 asyncio 上下文中 await 使用。
        """
        client = self.ensure_action_client(action_name, action_type)
        available = await client.wait_for_server(timeout_sec=2.0)
        if not available:
            self.get_logger().error(f"[ROS2Bridge] Action server not available: {action_name}")
            return None, None

        goal_future = client.send_goal_async(goal_msg, feedback_callback=feedback_cb)
        goal_handle = await goal_future
        if not goal_handle.accepted: # type: ignore
            self.get_logger().warn(f"[ROS2Bridge] Goal rejected: {action_name}")
            return goal_handle, None

        result_future = goal_handle.get_result_async() # type: ignore
        return goal_handle, result_future
