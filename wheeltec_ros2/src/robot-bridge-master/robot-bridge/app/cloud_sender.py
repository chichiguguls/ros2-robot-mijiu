import websocket
import threading
from queue import Queue
import json
from std_msgs.msg import String
import time
import re
import base64
from app import robot_id


class CloudSender:
    def __init__(self, url, publish_robot_speak, reconnect_interval=5, odom_handler=None, navigate_handler=None, logger=None):
        """
        :param url: 云端 websocket 地址
        :param publish_robot_speak: MainNode.publish_robot_speak (lambda s)
        """
        self.url = url
        self._connected = False
        self._stop_event = threading.Event()  # 用于安全停止 run_forever 循环
        self.queue = Queue()
        self.publish_robot_speak = publish_robot_speak
        self.reconnect_interval = reconnect_interval

        self.odom_handler = odom_handler
        self.navigate_handler = navigate_handler

        self.log = logger

        #self.count = 0
        #self._b64_buffer = ""

        self.ws = websocket.WebSocketApp(
            url,
            on_open=self.on_open,
            on_message=self.on_message,
            on_error=self.on_error,
            on_close=self.on_close
        )

        self._closed = False
        self._ws_thread = threading.Thread(target=self._run_ws, daemon=True)
        self._send_thread = threading.Thread(target=self._send_loop, daemon=True)
        self._ws_thread.start()
        self._send_thread.start()

    def _run_ws(self):
        while not self._stop_event.is_set():
            if not self._connected:
                try:
                    print("[CloudSender] 尝试连接 WebSocket ...")
                    self.ws.run_forever(ping_interval=20, ping_timeout=5)
                except Exception as e:
                    print(f"[CloudSender] run_forever 异常: {e}")
                print(f"[CloudSender] 连接失败，{self.reconnect_interval}s 后重试")
                time.sleep(self.reconnect_interval)
            else:
                time.sleep(1)

    def on_open(self, ws):
        self._connected = True
        if self.log:
            self.log.info("[CloudSender] connected")
        else:
            print("CloudSender connected")

    def on_message(self, ws, message):
        try:
            #print(message)
            data = json.loads(message)
        except Exception:
            #import re
            #msg_fixed = re.sub(r'(\w+)=', r'"\1":', message).replace("'", '"')
            return
            #data = json.loads(msg_fixed)
        #print(f"预设的值：{robot_id}，传递的值：{data.get('receivingUserId') }")
        if str(data.get("receivingUserId") or "") != str(robot_id):
            return
            
        # 自然的语音对话
        if data.get("message_location") == "robot_6" and data.get("type") == "audio_chunk":
            chunk_base64 = data.get("message", "")
            is_last = data.get("isLast") is True  # True/False
            #print(f"[CloudSender] 收到 chunk, isLast={data.get('isLast')}, 长度={len(chunk_base64)}")
            try:
                payload = json.dumps({
                    "chunk": chunk_base64,
                    "final": is_last
                })
                self.publish_robot_speak(payload)
            except Exception as e:
                print(f"错误是：{e}")
        # 最终的对话
        elif data.get("message_location") == "robot_7" and data.get("type") == "audio_chunk":
            chunk_base64 = data.get("message", "")
            final_audio = data.get("message_location", "")
            is_last = data.get("isLast") is True  # True/False
            #print(f"[CloudSender] 收到 chunk, isLast={data.get('isLast')}, 长度={len(chunk_base64)}")
            try:
                payload = json.dumps({
                    "chunk": chunk_base64,
                    "final": is_last,
                    "final_audio" : final_audio
                })
                self.publish_robot_speak(payload)
            except Exception as e:
                print(f"错误是：{e}")
        # 播放音乐
        elif data.get("message_location") == "robot_9" and data.get("type") == "audio_chunk":
            
            mp3_url = data.get("message", "")
            mp3_flag = data.get("mp3_flag")
            try:
                payload = json.dumps({
                    "chunk": mp3_url,
                    "mp3_flag": mp3_flag
                })
                self.publish_robot_speak(payload)
            except Exception as e:
                print(f"错误是：{e}")
        
        # 定点讲解
        elif data.get("message_location") == "robot_14" and data.get("type") == "audio_chunk":
            
            mp3_url = data.get("message", "")
            position_flag = data.get("position_flag")
            try:
                payload = json.dumps({
                    "chunk": mp3_url,
                    "position_flag": position_flag
                })
                self.publish_robot_speak(payload)
            except Exception as e:
                print(f"错误是：{e}")
        
        # 调大音量
        elif data.get("message_location") == "robot_10":
            voice_value = data.get("voice_value")
            try:
                payload = json.dumps({
                    "chunk": "",
                    "voice_value": voice_value
                })
                self.publish_robot_speak(payload)
            except Exception as e:
                print(f"错误是：{e}")

        # 机器人行动
        elif data.get("message_location") == "robot_8":
            try:
                if not self.odom_handler or not self.navigate_handler:
                    print("[CloudSender] OdomHandler 或 NavigateHandler 未注入")
                    return
                
                # 1️⃣ 获取说话人角度
                current_angle = self.odom_handler.get_awake_angle()  
                print(f"当前说话人角度：{current_angle}")

                self.odom_handler.rotate_to_angle(current_angle)

                # 2️⃣ 获取当前位姿
                current_pose = self.odom_handler.get_current_pose()  # 返回 PoseStamped
                print(f"当前位姿：{current_pose}")

                # 3️⃣ 订阅 face_distance 或直接用最新缓存
                distance = self.odom_handler.get_face_distance()  # 这里可以是订阅回调缓存的最新值
                print(f"当前人员距离：{distance}")

                # 4️⃣ 计算前方目标坐标
                target_pose = self.odom_handler.calc_target_pose(current_pose, current_angle, distance)
                print(f"前方目标坐标: {target_pose}")

                # 5️⃣ 调用导航
                self.navigate_handler.send_goal(target_pose)

            except Exception as e:
                if self.log:
                    self.log.error(f"[CloudSender] robot_8 处理错误: {e}")
                else:
                    print("[CloudSender] robot_8 处理错误:", e)
            

    def on_error(self, ws, error):
        if self.log:
            self.log.error(f"[CloudSender] error: {error}")
        else:
            print("WebSocket error:", error)

    def on_close(self, ws, code, msg):
        self._connected = False
        if self.log:
            self.log.warning(f"[CloudSender] closed {code} {msg}")
        else:
            print(f"[CloudSender] closed {code} {msg}")

    def _send_loop(self):
        while True:
            msg = self.queue.get()
            try:
                self.ws.send(msg)
            except Exception as e:
                if self.log:
                    self.log.error(f"[CloudSender] send failed: {e}")
                else:
                    print("Send failed:", e)

    def send_text(self, text: str):
        self.queue.put(text)

    def close(self):
        """安全关闭 CloudSender"""
        print("[CloudSender] Closing...")
        self._closed = True
        self._stop_event.set()
        try:
            self.ws.close()
        except:
            pass
        # 等待线程退出
        if self._ws_thread.is_alive():
            self._ws_thread.join(timeout=1)
        if self._send_thread.is_alive():
            self._send_thread.join(timeout=1)
        print("[CloudSender] Closed cleanly.")