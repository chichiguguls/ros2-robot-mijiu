from rclpy.node import Node
from std_msgs.msg import String
import threading
import subprocess
from datetime import datetime
import pyaudio


class TTSNode(Node):
    def __init__(self):
        super().__init__('tts_node')
        self.is_playing = False
        #self.first_msg_ignored = False
        self.current_process = None

    def listener_callback(self, msg: String):
        text = str(msg).strip()
        if text:
            #now = datetime.now().strftime("%H:%M:%S")
            #self.get_logger().info(f"[{now}]🔊 播放音频 URL: {text}")
            threading.Thread(target=self._play_url_async, args=(text,), daemon=True).start()

    def _play_url_async(self, url: str):
        """独立线程播放音频，可被 stop_playback 打断"""
        try:
            # 打印当前默认输出设备
            p = pyaudio.PyAudio()
            default_output = p.get_default_output_device_info()
            self.get_logger().info(f"[TTSNode] ffplay 将使用系统默认音频设备: {default_output['name']} (index={default_output['index']})")
            p.terminate()
            # 启动播放进程并保存句柄
            self.current_process = subprocess.Popen(
                ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", url]
            )
            self.is_playing = True
            self.current_process.wait()  # 阻塞直到播放完
        except Exception as e:
            self.get_logger().error(f"播放失败: {e}")
        finally:
            self.is_playing = False
            self.current_process = None
            #self.get_logger().info("✅ 播放完成")

    def stop_playback(self):
        """打断当前播放"""
        if self.current_process and self.current_process.poll() is None:
            #self.get_logger().info("⏹ 手动打断播放")
            self.current_process.terminate()
            self.current_process.wait(timeout=1)
            self.current_process = None
            self.is_playing = False
