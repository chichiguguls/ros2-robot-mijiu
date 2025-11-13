import asyncio
import json
import logging
import uuid
from aiomqtt import Client, MqttError

logger = logging.getLogger(__name__)

class MQTTClient:
    def __init__(self, brokers, client_id: str | None = None):
        """
        brokers: list of (host, port, username, password) tuples
        """
        self.brokers = brokers
        self.client_id = f"robot_bridge_{uuid.uuid4().hex[:8]}"
        self._client = None
        self._connected = False
        self._tasks: list[asyncio.Task] = []
        self._current_idx = None
        self._subscriptions: dict[str, asyncio.coroutine] = {}  # type: ignore # 保存订阅信息，重连后自动恢复
        self._stop_event = asyncio.Event()  # 用于优雅停止所有循环

    async def connect_loop(self, on_connect=None, retry_interval=5):
        """
        自动重连循环 + 多 broker 冗余支持
        修改说明：去掉 await Future 挂起，改为循环 + 异常保护
        """
        while not self._stop_event.is_set():
            for idx, (host, port, username, password) in enumerate(self.brokers):
                try:
                    logger.info(f"Trying broker {host}:{port}")
                    async with Client(
                        host, port,
                        username=username,
                        password=password,
                        identifier=self.client_id,
                    ) as client:
                        self._client = client
                        self._connected = True
                        self._current_idx = idx
                        logger.info(f"Connected to broker {host}:{port}")

                        # 重连后重新订阅之前的 topic
                        for topic, callback in self._subscriptions.items():
                            await self._start_subscription(topic, callback)

                        if on_connect:
                            if asyncio.iscoroutinefunction(on_connect):
                                await on_connect(self)
                            else:
                                on_connect(self)

                        # 等待直到掉线或 stop_event
                        await self._stop_event.wait()

                except MqttError as e:
                    logger.error(f"MQTT connection error with {host}:{port} - {e}")
                finally:
                    # 掉线或异常时取消订阅任务
                    for t in self._tasks:
                        t.cancel()
                    self._tasks.clear()
                    self._connected = False
                    self._client = None
                    self._current_idx = None

            await asyncio.sleep(retry_interval)

    async def disconnect(self):
        """
        主动断开连接：取消订阅任务 + 清理 client
        """
        self._stop_event.set()  # 通知所有循环停止
        if self._connected and self._client:
            self._connected = False
            self._client = None
        for t in self._tasks:
            t.cancel()
        self._tasks.clear()
        logger.info("Disconnected manually")

    async def publish(self, topic: str, payload: dict):
        if not self._connected or not self._client:
            raise RuntimeError("MQTT not connected")
        message = json.dumps(payload, ensure_ascii=False)  # ✅ 保留中文
        await self._client.publish(topic, message.encode(), qos=0)
        logger.debug(f"Published to {topic}: {message}")

    async def subscribe(self, topic: str, callback):
        """
        Subscribe and handle messages with callback(topic, payload_dict)
        保存订阅信息，以便重连后自动恢复
        """
        self._subscriptions[topic] = callback
        if self._connected:
            await self._start_subscription(topic, callback)

    async def _start_subscription(self, topic: str, callback):
        """
        内部函数：启动订阅循环
        修改说明：捕获 CancelledError 和 GeneratorExit，防止 Task pending 错误
        """
        async def _sub_loop():
            try:
                while self._connected and self._client and not self._stop_event.is_set():
                    try:
                        await self._client.subscribe(topic, qos=0)  # type: ignore
                        logger.info(f"Subscribed to {topic}")

                        async for message in self._client.messages:  # type: ignore
                            try:
                                payload = json.loads(message.payload.decode())  # type: ignore
                            except json.JSONDecodeError:
                                logger.warning(f"Invalid JSON payload on {message.topic}: {message.payload}")
                                continue
                            asyncio.create_task(callback(message.topic, payload))

                    except MqttError as e:
                        logger.error(f"Error in subscription loop for {topic}: {e}")
                        await asyncio.sleep(2)  # 延迟重试
                    else:
                        break  # 正常退出

            except (asyncio.CancelledError, GeneratorExit):
                logger.info(f"Subscription loop for {topic} cancelled or generator closed")

        task = asyncio.create_task(_sub_loop())
        self._tasks.append(task)

    async def heartbeat(self, topic: str, interval: int):
        """
        心跳任务
        修改说明：使用 self._stop_event 代替外部 stop_event，安全退出
        """
        try:
            while not self._stop_event.is_set():
                if self._connected:
                    try:
                        await self.publish(topic, {"status": "ok"})
                        logger.debug(f"Heartbeat sent to {topic}")
                    except Exception as e:
                        logger.warning(f"Heartbeat failed: {e}")
                else:
                    logger.debug("Heartbeat skipped: MQTT not connected")
                await asyncio.sleep(interval)
        except asyncio.CancelledError:
            logger.info("Heartbeat task cancelled")
        except GeneratorExit:
            logger.info("Heartbeat generator closed")
