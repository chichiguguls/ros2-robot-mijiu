# dialog_handler.py
import asyncio
import json
from typing import Callable
from app import mqtt_cfg, robot_id
from datetime import datetime
from voice_node.summon_handler import SummonHandler

class DialogHandler:
    def __init__(self, publish_robot_speak: Callable[[str], None],
                 mqtt_client,
                 loop,
                 logger,
                 publish_awake_flag: Callable[[int], None],
                 on_summon_command: Callable[[bool], None] = None):  # ✅ 新增召唤回调
        """
        publish_awake_flag: function(int) -> None  # Int8 类型 (0/1)
        on_summon_command: function(bool) -> None  # 召唤命令回调
        """
        self.publish_robot_speak = publish_robot_speak
        self.mqtt = mqtt_client #  保存 mqtt client
        self.log = logger
        self.loop = loop  # 保存主 asyncio loop
        self.publish_awake_flag = publish_awake_flag
        self.on_summon_command = on_summon_command
        
        # 🔹 新增：召唤处理器
        self.summon_handler = SummonHandler(
            on_summon_detected=self.handle_summon_detected,
            logger=logger
        )

    def on_voice_words(self, msg):
        user_text = msg.data
        try:
            # 🔹 解析语音文本
            text_msg = None
            text_content = ""
            
            try:
                text_msg = json.loads(user_text)
                text_content = text_msg.get("msg", "")
                text_msg["robotId"] = robot_id
            except json.JSONDecodeError:
                if user_text == '小车唤醒':
                    text_msg = {"robotId": robot_id, "isFinal": True, "msg": "你好，大白"}
                    text_content = "你好，大白"
                else:
                    self.log.warning(f"[DialogHandler] 忽略非 JSON 消息: {user_text}")
                    return
            
            # 🔹 优先检查召唤命令
            if text_content:
                command_type = self.summon_handler.process_voice_command(text_content)
                
                if command_type == "summon":
                    # 播放确认语音
                    self.publish_robot_speak(json.dumps({
                        "chunk": "我来啦！",
                        "final": True
                    }, ensure_ascii=False))
                    return  # 召唤命令处理完毕，不再转发到MQTT
                
                elif command_type == "cancel":
                    # 播放取消确认
                    self.publish_robot_speak(json.dumps({
                        "chunk": "好的，不去了",
                        "final": True
                    }, ensure_ascii=False))
                    return
            
            # 🔹 普通对话，转发到MQTT
            if self.mqtt and self.mqtt._connected:
                topic = mqtt_cfg["task_msg_topic"]

                asyncio.run_coroutine_threadsafe(
                    self.mqtt.publish(topic, text_msg),
                    self.loop
                )
                now = datetime.now().strftime("%H:%M:%S")
                self.log.info(f"[{now}][DialogHandler] 已转发到 MQTT: {user_text}, topic: {topic}")

                # ✅ 当 isFinal 为 True 时，发布 0（Int8）表示关闭监听
                if text_msg.get("isFinal", False):
                    self.publish_awake_flag(0)

        except Exception as e:
            self.log.error(f"[DialogHandler] failed to process voice: {e}")
    
    def handle_summon_detected(self):
        """处理召唤命令被检测到"""
        self.log.info("🚗 触发召唤模式")
        
        # 调用召唤回调（触发位置检测和导航）
        if self.on_summon_command:
            self.on_summon_command(True)
