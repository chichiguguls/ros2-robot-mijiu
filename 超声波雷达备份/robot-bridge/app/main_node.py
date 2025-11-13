#!/usr/bin/env python3
import asyncio
import json
from node.tts_node import TTSNode
from rclpy.node import Node
from std_msgs.msg import String, Int8, UInt32
from concurrent.futures import ThreadPoolExecutor
from app.cloud_sender import CloudSender
import traceback
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from voice_node.audio_handler import AudioHandler
from voice_node.dialog_handler import DialogHandler
from voice_node.tts_handler import TTSHandler
from voice_node.control_handler import ControlHandler
from voice_node.vad_asr import VADASRController

from app import robot_id

from action_node.odom_handler import OdomHandler
from action_node.navigate_handler import NavigateHandler
# from action_node.person_locator import PersonLocatorHandler  # 旧版单一定位
from action_node.hybrid_person_locator import HybridPersonLocator  # 🔹 新版混合定位

#     音频采集 + ASR Node
#     - 订阅 /awake_flag 判断唤醒状态
#     - 订阅 /awake_angle 可用于定位或增强唤醒逻辑
#     - 订阅 /tts_done 在 TTS 播报完成后自动唤醒
#     - 发布 /voice_words (识别文本)
#     - 发布 /voice_flag  (事件标志)

class MainNode(Node):
    def __init__(self, mqtt_client, loop=None):
        super().__init__('voice_main_node')
        self.mqtt_client = mqtt_client
        self.loop = loop or asyncio.get_event_loop()


         # ---- 导航模块 ----
        self.odom_handler = OdomHandler(self)
        self.navigate_handler = NavigateHandler(self)
        self.person_locator = HybridPersonLocator(self)  # 🔹 混合人体定位
        # ---- 导航模块 ----

        #self.pub_awake_angle = self.create_publisher(UInt32, '/awake_angle', 10)

        # ---- publishers ----
        self.pub_voice_words = self.create_publisher(String, '/voice_words', 10)
        self.pub_voice_flag = self.create_publisher(Int8, '/voice_flag', 10)
        self.pub_robot_speak = self.create_publisher(String, '/robot_speak', 10)
        self.pub_tts_done = self.create_publisher(Int8, '/tts_done', 10)
        self.pub_awake_flag = self.create_publisher(Int8, '/awake_flag', 10)

        # ---- wrapper ----
        self.publish_voice_words = lambda s: self.pub_voice_words.publish(String(data=s))
        self.publish_voice_flag = lambda v: self.pub_voice_flag.publish(Int8(data=int(v)))
        self.publish_robot_speak = lambda s: self.pub_robot_speak.publish(String(data=s))
        self.publish_tts_done = lambda v: self.pub_tts_done.publish(Int8(data=int(v)))
        self.publish_awake_flag = lambda v: self.pub_awake_flag.publish(Int8(data=int(v)))

        # 🔹 QoS: RELIABLE + KEEP_ALL + depth 足够大
        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            history=HistoryPolicy.KEEP_ALL,
            depth=50 # 🔹 保证队列足够大
        )

        # ---- cloud / handlers ----
        self.cloud_sender = CloudSender(
            url=f"ws://websocket.lovelyrobot.cn:8874/webSocket/{robot_id}",
            publish_robot_speak=self.publish_robot_speak,
            odom_handler = self.odom_handler,
            navigate_handler = self.navigate_handler,


            logger=self.get_logger()
        )

        self.tts_handler = TTSHandler(
            publish_tts_done=self.publish_tts_done,
            logger=self.get_logger()
        )
        # ---- handlers: 传入上面的 publish wrapper ----
        self.audio_handler = AudioHandler(
            publish_voice_words=self.publish_voice_words,
            publish_voice_flag=self.publish_voice_flag,
            tts_handler=self.tts_handler,
            logger=self.get_logger()
        )
        self.dialog_handler = DialogHandler(
            publish_robot_speak=self.publish_robot_speak,
            mqtt_client=self.mqtt_client,
            loop=loop,
            publish_awake_flag=self.publish_awake_flag,
            on_summon_command=self.handle_summon_command,  # 🔹 新增召唤回调
            logger=self.get_logger()
        )

        self.control_handler = ControlHandler(
            publish_awake_flag=self.publish_awake_flag,
            logger=self.get_logger()
        )

        self.tts_node = TTSNode()

        # ---- subscriptions ----
        self.sub_awake = self.create_subscription(Int8, '/awake_flag', self._on_awake_flag, 10)
        self.sub_awake_angle = self.create_subscription(UInt32, '/awake_angle', self._on_awake_angle, 10)
        self.sub_tts_done = self.create_subscription(Int8, '/tts_done', self._on_tts_done, 10)
        self.sub_voice_words = self.create_subscription(String, '/voice_words', self._on_voice_words, 10)
        self.sub_robot_speak = self.create_subscription(String, '/robot_speak', self._on_robot_speak, qos_profile)
        
        # 🔹 新增：订阅里程计（用于人体定位）
        from nav_msgs.msg import Odometry
        self.sub_odom = self.create_subscription(Odometry, '/odom', self._on_odom, 10)

         # ASR 初始化为 None，等待唤醒状态触发
        self.asr_controller = None # 延迟初始化
        self._executor = ThreadPoolExecutor(max_workers=6)

        # # ---- 初始化角度缓存 ----
        # self.current_angle = 0

        # # ---- 启动串口读取线程 ----
        # self.angle_thread = threading.Thread(target=self._publish_angle_loop, daemon=True)
        # self.angle_thread.start()

        self.get_logger().info("MainNode initialized and handlers attached (with Int8/UInt32 types).")

    # ---- helper ----
    def _submit(self, fn, *args, **kwargs):
        future = self._executor.submit(fn, *args, **kwargs)
        def _cb(f):
            try:
                f.result()
            except Exception as e:
                self.get_logger().error(f"Handler exception: {e}\n{traceback.format_exc()}")
        future.add_done_callback(_cb)
        return future

    # ---- callbacks : 只把消息委托给 handler----
    def _on_awake_flag(self, msg: Int8):
         # 简短快速：直接提交给控制器处理
        self.awake_flag = bool(msg.data)
        self.audio_handler.on_awake_flag(msg)
        if self.awake_flag:
            # 延迟初始化 ASR
            self.start_asr_if_needed()
        else:
            self.stop_asr()

    def _on_awake_angle(self, msg: UInt32):
        self._submit(self.audio_handler.on_awake_angle, msg)
        self._submit(self.odom_handler.on_awake_angle, msg)
        # 🔹 新增：转发给人体定位器
        self.person_locator.on_awake_angle(msg)

    def _on_tts_done(self, msg: Int8):
         # tts 完成 —— 通知 control 和 audio handler
        self._submit(self.audio_handler.on_tts_done, msg)
        self._submit(self.control_handler.on_tts_done, msg)

    def _on_voice_words(self, msg: String):
        self._submit(self.dialog_handler.on_voice_words, msg)

    def _on_robot_speak(self, msg: String):
        try:
            payload = json.loads(msg.data)
            chunk = payload["chunk"]
            final = payload.get("final", False)

            #print(f"[TTSHandler] 接收到第 {self.count} 条音频数据。 是否final:{payload.get('final')}")
            if payload.get("final_audio"):
                self.tts_handler.play_final_audio_stream(chunk, isLast=final)
                if final:
                    self.handle_asr_done(0) #关闭语音
            elif payload.get("mp3_flag"):
                self.tts_node.stop_playback()
                self.tts_node.listener_callback(chunk)
                self.handle_asr_done(1) #开启语音
            elif payload.get("position_flag"):
                self.tts_node.stop_playback()
                self.tts_node.listener_callback(chunk)
                #self.handle_asr_done(1) #开启语音
            elif payload.get("voice_value"):
                if payload.get("voice_value") == '1':
                    self.tts_handler.adjust_volume("up")
                elif payload.get("voice_value") == '2':
                    self.tts_handler.adjust_volume("down")
            else:
                self.tts_handler.play_audio_stream(chunk, isLast=final)
        except Exception as e:
            self.get_logger().error(f"[TTSHandler] playback error: {e}")

    def handle_asr_done(self, done: int):
        """统一处理 asr 完成事件"""
        self._submit(lambda: self.publish_awake_flag(done))

    def start_asr_if_needed(self):
        if not hasattr(self, '_asr_running'):
            self._asr_running = False
        if self.asr_controller is None:
            self.asr_controller = VADASRController(
                on_result_callback=self.audio_handler.handle_recognized_text,
                publish_awake_flag=self.handle_asr_done
            )
        if not self._asr_running:
            self.asr_controller.start_listening()
            self._asr_running = True

    def stop_asr(self):
        if self.asr_controller and self._asr_running:
            self.asr_controller.stop_listening()
            self._asr_running = False
    
    # ==================== 🔹 新增：召唤功能回调 ====================
    
    def _on_odom(self, msg):
        """里程计回调"""
        self.person_locator.on_odom(msg)
    
    def handle_summon_command(self, is_summon: bool):
        """
        处理召唤命令
        
        Args:
            is_summon: True=召唤, False=取消
        """
        if not is_summon:
            self.get_logger().info('🛑 取消召唤')
            return
        
        self.get_logger().info('🎯 开始处理召唤命令')
        
        # 1. 使用混合定位找到人体位置
        person_pose = self.person_locator.locate_person()
        
        if person_pose is None:
            self.get_logger().error('❌ 无法定位人体位置')
            # 播放错误提示
            self.publish_robot_speak(json.dumps({
                "chunk": "抱歉，我不知道你在哪里",
                "final": True
            }, ensure_ascii=False))
            return
        
        # 2. 触发导航
        self.get_logger().info(
            f'🚗 导航到人体位置: x={person_pose.pose.position.x:.2f}, '
            f'y={person_pose.pose.position.y:.2f}'
        )
        
        try:
            self.navigate_handler.send_goal(person_pose)
            self.get_logger().info('✅ 导航命令已发送')
        except Exception as e:
            self.get_logger().error(f'❌ 导航失败: {e}')
            self.publish_robot_speak(json.dumps({
                "chunk": "抱歉，我过不去",
                "final": True
            }, ensure_ascii=False))
    
    # def _publish_angle_loop(self):
    #     """持续读取 M260C 串口并发布角度"""
    #     try:
    #         ser = serial.Serial('/dev/ttyCH343USB0', 115200, timeout=0.1)
    #     except Exception as e:
    #         self.get_logger().error(f"Failed to open serial: {e}")
    #         return

    #     while rclpy.ok():
    #         try:
    #             data = ser.read(16)  # 根据 M260C 协议读取帧
    #             if len(data) < 8:
    #                 continue

    #             # 检查帧头和类型（示例，需根据协议调整）
    #             if data[0] == 0xAA and data[1] == 0x55 and data[2] == 0x37:
    #                 angle = data[6]
    #                 self.current_angle = angle

    #                 msg = UInt32()
    #                 msg.data = angle
    #                 self.pub_awake_angle.publish(msg)

    #                 self.get_logger().debug(f"Published DOA angle: {angle}°")
    #             time.sleep(0.01)
    #         except Exception as e:
    #             self.get_logger().error(f"Angle read error: {e}")
    #             time.sleep(0.1)