# audio_handler.py
# 仅负责 audio 相关的业务逻辑（不创建 ROS publisher/subscription）
import json
from typing import Callable
from app import mqtt_cfg, robot_id

class AudioHandler:
    def __init__(self, publish_voice_words: Callable[[str], None],
                 publish_voice_flag: Callable[[int], None],
                 logger,
                 tts_handler=None):
        """
        publish_voice_words: function(str) -> None
        publish_voice_flag: function(int) -> None   # ✅ Int8 类型 (0/1)
        logger: node.get_logger()
        """
        self.publish_voice_words = publish_voice_words
        self.publish_voice_flag = publish_voice_flag
        self.log = logger
        self.awake = False
        self.tts_handler = tts_handler  # 保存 TTSHandler

    def on_awake_angle(self, msg):
        pass
        #self.log.info(f"[AudioHandler] awake angle: {msg.data}")

    def on_awake_flag(self, msg):
        self.awake = (msg.data != 0)
        #self.log.info(f"[AudioHandler] awake set to {self.awake}")

    def on_tts_done(self, msg):
        # TTS 播放结束：可以恢复麦克风或启用 VAD
        if msg.data != 0:
            #self.log.info("[AudioHandler] TTS done -> resume listening")
            self.awake = True

    def handle_recognized_text(self, text: str, is_final=False, error=None):
        """
        text: ASR 识别结果
        is_final: 是否最终结果
        error: 如果 ASR 出错，这里传 error 信息
        """
        if error:
            self.log.warning(f"[AudioHandler] ASR error: {error}")
            return

        if text:
            # 🔹 打断当前 TTS 播放（确保新语音优先）
            if self.tts_handler:
                try:
                    self.tts_handler.interrupt()
                    self.log.debug("[AudioHandler] TTS interrupted due to new speech")
                except Exception as e:
                    self.log.error(f"[AudioHandler] Failed to interrupt TTS: {e}")

            payload = {"robotId": robot_id, "isFinal": is_final, "msg": text}
            payload = json.dumps(payload, ensure_ascii=False)

            # 只在最终识别结果时发布
            self.publish_voice_words(payload)
            if is_final:
                # ✅ 改成 Int8 数值发布（1 表示识别结束）
                self.publish_voice_flag(1)
