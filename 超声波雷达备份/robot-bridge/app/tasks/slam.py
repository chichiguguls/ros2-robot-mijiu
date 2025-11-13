# app/tasks/slam.py
import asyncio
import logging

logger = logging.getLogger(__name__)

# 示例：按你的实际包替换
# from slam_toolbox.srv import ToggleInteractive  # 举例
# from nav_msgs.msg import OccupancyGrid          # 举例

async def execute(ros2_bridge, action: str = "start", **params):
    """
    示例：
      - action="start"：开始建图（调用某个服务/动作）
      - action="stop"：停止建图/保存地图
      - action="status"：读取建图状态（通过订阅的最近一帧或再调用服务）
    """
    logger.info(f"[slam] action={action}, params={params}")

    # ★ 示例 1：订阅建图状态（比如某个状态话题），读取最近一帧
    # ros2_bridge.ensure_subscription("/slam/state", YourStateMsg, callback=None, cache_last=True)
    # state = ros2_bridge.get_last_message("/slam/state")

    # ★ 示例 2：调用服务启动/停止（根据你的 SLAM 包替换类型与名称）
    # if action == "start":
    #     req = ToggleInteractive.Request()
    #     req.enable = True
    #     fut = ros2_bridge.call_service_async("/slam_toolbox/toggle_interactive", ToggleInteractive, req)
    #     await _await_future(fut, "[slam] start")
    # elif action == "stop":
    #     req = ToggleInteractive.Request()
    #     req.enable = False
    #     fut = ros2_bridge.call_service_async("/slam_toolbox/toggle_interactive", ToggleInteractive, req)
    #     await _await_future(fut, "[slam] stop")

    # ★ 示例 3：如果需要发布某些控制话题，也可以用 ensure_publisher + publish_msg
    # pub = ros2_bridge.ensure_publisher("/some/topic", SomeMsgType, qos=10)
    # msg = SomeMsgType(...)
    # ros2_bridge.publish_msg("/some/topic", msg)

    logger.info("[slam] done (template)")

async def _await_future(fut, tag: str, timeout: float = 5.0):
    """在 asyncio 场景下等待 rclpy Future 完成（ROS2 线程会驱动它）。"""
    try:
        # 简单轮询等待（因为 rclpy 的 Future 不是 asyncio.Future）
        step = 0.05
        waited = 0.0
        while not fut.done() and waited < timeout:
            await asyncio.sleep(step)
            waited += step
        if not fut.done():
            raise TimeoutError(f"{tag} service timeout")
        result = fut.result()
        return result
    except Exception as e:
        logging.getLogger(__name__).error(f"{tag} failed: {e}")
        return None
