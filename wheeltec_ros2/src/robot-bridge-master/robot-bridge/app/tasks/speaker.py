# app/tasks/speaker.py
import logging
import asyncio
from std_msgs.msg import String
from app import ros2_cfg

logger = logging.getLogger(__name__)

async def execute(ros2_bridge, text: str, topic: str = ros2_cfg["msg_topic"], duration: float = 0):
    """
    机器人语音播报任务
    ros2_bridge: ROS2Bridge 实例
    text: 要播报的文字
    topic: ROS2 topic，语音节点订阅该 topic 播报 TTS
    duration: 可选，播报持续时间（秒）
    """
    # 确保 publisher 已存在
    ros2_bridge.ensure_publisher(topic, String)

    # 发布消息
    msg = String()
    msg.data = text
    ros2_bridge.publish_msg(topic=topic, msg=msg)
    logger.info(f"小车说话：{text}")

    # 可选延时清空
    if duration > 0:
        await asyncio.sleep(duration)
        msg.data = ""
        ros2_bridge.publish_msg(topic=topic, msg=msg)
        logger.info("[speaker] duration elapsed -> clear message")
