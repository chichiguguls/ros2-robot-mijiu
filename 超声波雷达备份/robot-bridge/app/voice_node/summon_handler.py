#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
召唤命令处理器
识别用户语音中的召唤命令（"过来"、"来这儿"等）
"""

import re
from typing import Callable


class SummonHandler:
    """召唤命令处理器"""
    
    def __init__(self, 
                 on_summon_detected: Callable[[], None],
                 logger):
        """
        Args:
            on_summon_detected: 检测到召唤命令时的回调
            logger: 日志对象
        """
        self.on_summon_detected = on_summon_detected
        self.log = logger
        
        # 召唤关键词列表
        self.summon_keywords = [
            "过来", "过来一下", "过来吧",
            "来这儿", "来这里", "来一下",
            "到这里来", "到我这里来",
            "走过来", "跟我来",
            "来", "来吧"  # 简短版本
        ]
        
        # 取消召唤关键词
        self.cancel_keywords = [
            "算了", "不用了", "停下",
            "取消", "别来了"
        ]
        
    def process_voice_command(self, text: str) -> str:
        """
        处理语音命令，判断命令类型
        
        Args:
            text: 语音识别文本
            
        Returns:
            str: "summon" 召唤命令, "cancel" 取消命令, None 其他命令
        """
        text = text.strip()
        
        # 检查取消命令
        for keyword in self.cancel_keywords:
            if keyword in text:
                self.log.info(f'🛑 检测到取消命令: "{text}"')
                return "cancel"
        
        # 检查召唤命令
        for keyword in self.summon_keywords:
            if keyword in text:
                self.log.info(f'🎯 检测到召唤命令: "{text}"')
                self.on_summon_detected()
                return "summon"
        
        return None



