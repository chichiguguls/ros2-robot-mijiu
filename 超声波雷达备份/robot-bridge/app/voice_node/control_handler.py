# control_handler.py
from typing import Callable
import time

class ControlHandler:
    def __init__(self, publish_awake_flag: Callable[[int], None], logger):
        """
        publish_awake_flag: function(int) -> None  # ✅ Int8 类型 (0/1)
        """
        self.publish_awake_flag = publish_awake_flag
        self.log = logger
        self.awake = False
        self.last_active = time.time()

    def on_awake_flag(self, msg):
        # msg is std_msgs/Int8 ✅
        self.awake = (msg.data != 0)
        self.last_active = time.time()
        self.log.info(f"[ControlHandler] awake set to {self.awake}")

    def on_tts_done(self, msg):
        # TTS done => auto-awake 或者进入 LISTENING
        if msg.data != 0:
            self.awake = True
            # ✅ 改为 Int8 值发布
            self.publish_awake_flag(1)
            self.log.info("[ControlHandler] tts done -> set awake = 1")
