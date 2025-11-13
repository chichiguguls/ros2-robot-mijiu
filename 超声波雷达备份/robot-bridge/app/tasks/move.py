# app/tasks/move.py
import asyncio
import logging

logger = logging.getLogger(__name__)

async def execute(ros2_bridge, linear=0.0, angular=0.0, duration=0, cmd_topic: str | None = None):
    """
    纯业务：移动 + 可选持续时长后停止
    """
    ros2_bridge.publish_cmd(linear=linear, angular=angular, topic=cmd_topic)
    logger.info(f"[move] linear={linear}, angular={angular}, duration={duration}")

    if duration and duration > 0:
        await asyncio.sleep(float(duration))
        ros2_bridge.publish_cmd(0.0, 0.0, topic=cmd_topic)
        logger.info("[move] duration elapsed -> stop")
