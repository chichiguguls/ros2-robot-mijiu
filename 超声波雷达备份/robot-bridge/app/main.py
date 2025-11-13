# app/main.py
import subprocess
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import asyncio
import logging
import threading
#import time  # 🔧 用于延迟确保 TTS 节点启动
#import os    # 🔧 用于绝对路径处理
from adapters.mqtt_client import MQTTClient
from adapters.ros2_client import ROS2Bridge
from app import mqtt_cfg, ros2_cfg, robot_id
from app.robot import RobotController
from std_msgs.msg import String  # 🔧 用于 Python 内部测试发布
#from node.tts_node import TTSNode  # 🔧 改为 import TTSNode，不再调用 run_tts_node
from app.main_node import MainNode

from rclpy.executors import MultiThreadedExecutor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ros2_bridge = None
robot = None

# ✅ 全局事件，用于等待 robot 初始化完成
robot_ready_event = asyncio.Event()


#def start_tts_subprocess():
    # 🔧 单独进程运行 tts ，使用绝对路径确保正确
    #tts_path = os.path.join(os.path.dirname(__file__), "../node/tts_node.py")
    #return subprocess.Popen([sys.executable, tts_path])


async def on_task_received(topic: str, payload: dict):
    # await robot_ready_event.wait()  # 等待 robot 初始化完成
    # task_name = payload.get("action")
    # params = payload.get("params", {})
    # await robot.handle_task(task_name, params)  # type: ignore
    # 检查是否包含 action
    await robot_ready_event.wait()
    # 检查是否包含 action
    task_name = payload.get("action")
    if task_name is None:
        logger.warning(f"Ignored MQTT payload without action: {payload}")
        return
    params = payload.get("params", {})

    # 🔹 最小化过滤，只保留 text 字段（示例）  
    filtered_params = {}
    if "text" in params:
       filtered_params["text"] = params.get("text") if payload.get("txyunMp3Url") is None else payload.get("txyunMp3Url")
        #filtered_params["txyunMp3Url"] = 

    await robot.handle_task(task_name, filtered_params) # type: ignore


async def on_connect(mqtt: MQTTClient):
    logger.info("on_connect triggered")
    task_topic = mqtt_cfg["task_topic"]
    status_topic = mqtt_cfg["status_topic"]

    #await mqtt.subscribe(task_topic, on_task_received)
    #logger.info(f"✅ Subscribed to {task_topic}")

    # 首次 提示机器人上线
    await mqtt.publish(status_topic, {"status": "online"})
    logger.info("✅ Reported online status")


async def heartbeat(mqtt: MQTTClient):
    topic = mqtt_cfg["heartbeat_topic"]
    interval = mqtt_cfg["heartbeat_interval"]
    while True:
        if mqtt._connected:
            try:
                await mqtt.publish(topic, {"status": "ok"})
                logger.debug(f"Heartbeat sent to {topic}")
            except Exception as e:
                logger.warning(f"Heartbeat failed: {e}")
        await asyncio.sleep(interval)


def ros2_thread(cmd_topic: str, loop: asyncio.AbstractEventLoop, mqtt: MQTTClient):
    global ros2_bridge, robot
    import rclpy
    rclpy.init()

    # 🔧 创建 语音相关处理话题
    voice_main_node = MainNode(mqtt, loop=loop)

    # 这里传入默认的 cmd_vel topic，但桥接层可发布/订阅任意 topic
    #ros2_bridge = ROS2Bridge(mqtt,cmd_topic, loop=loop)
    #robot = RobotController(ros2_bridge)

    #robot.register_task("move", "app.tasks.move")  # 注册模块
    #robot.register_task("speak", "app.tasks.speaker")  # 说话
    #robot.register_task("slam", "app.tasks.slam")  # 示例：后续你实现 slam.py 后即可用

    #ros2_bridge.bridge_voice_to_mqtt(ros2_cfg["vtm_topic"],ros2_cfg["vtmflag_topic"])   # ✅ 激活订阅转发

    


    # ✅ 在主线程 loop 里设置事件
    loop.call_soon_threadsafe(robot_ready_event.set)

     # 🔧 spin ROS2 bridge 和 TTSNode，保证在同一个 Context
        # 🔧 使用 while 循环 spin 多个节点
    try:
        while rclpy.ok():
            #rclpy.spin_once(ros2_bridge, timeout_sec=0.01)
            rclpy.spin_once(voice_main_node, timeout_sec=0.01)
            # rclpy.spin_once(audio_node, timeout_sec=0.01)  # 同一线程 spin 多节点


            # rclpy.spin_once(dialogue_node, timeout_sec=0.01) 
            # rclpy.spin_once(control_node, timeout_sec=0.01) 
        
        # executor = MultiThreadedExecutor() # 用 executor 驱动多个节点
        # executor.add_node(ros2_bridge)
        # executor.add_node(tts_node)
        # executor.add_node(audio_node)

        # executor.spin()  # 阻塞直到 shutdown

    except KeyboardInterrupt:
        pass
    finally:
        # executor.shutdown() # type: ignore
        #audio_node.destroy_node()
        voice_main_node.destroy_node()
        #ros2_bridge.destroy_node()
        rclpy.shutdown()


async def main():

    brokers = [(b["host"], b["port"], b["username"], str(b["password"])) for b in mqtt_cfg["brokers"]]
    cmd_topic = ros2_cfg["cmd_topic"]

    loop = asyncio.get_running_loop()  # 主线程里

    mqtt = MQTTClient(brokers=brokers, client_id=str(robot_id))

    # 启动 ROS2 线程
    threading.Thread(target=ros2_thread, args=(cmd_topic, loop, mqtt), daemon=True).start()

    

    # 启动时建立 MQTT 连接 + 心跳
    asyncio.create_task(mqtt.connect_loop(on_connect=on_connect))

    stop_event = asyncio.Event()  # 用于优雅停止心跳任务
    topic = mqtt_cfg["heartbeat_topic"]
    interval = mqtt_cfg["heartbeat_interval"]
    asyncio.create_task(mqtt.heartbeat(topic=topic, interval=interval))  # 心跳机制

    try:
        # 保持运行
        await asyncio.Event().wait()  # 阻塞，直到手动退出
    except KeyboardInterrupt:
        logger.info("Received Ctrl+C, shutting down...")
    finally:
        stop_event.set()  # 通知 heartbeat 停止
        await mqtt.disconnect()  # 断开 MQTT 并取消订阅任务
        # 🔧 关闭 TTS 独立进程
        #tts_proc.terminate()
        #tts_proc.wait()


if __name__ == "__main__":
    asyncio.run(main())
