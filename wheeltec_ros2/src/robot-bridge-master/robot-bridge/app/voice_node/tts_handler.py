import threading
import queue
import base64
import pyaudio
from collections import deque
import time
from threading import Event

import numpy as np

class TTSHandler:
    """
    TTSHandler: 用于流式播放 TTS 音频并支持打断。
    
    功能：
    1. 接收服务端 Base64 PCM 音频块，解码后播放。
    2. 首次接收到音频时调用 publish_tts_done(True)，用于触发监听或打断。
    3. 支持 interrupt() 中断当前播放，立即停止声音并清空缓冲。
    4. 支持多轮播放，播放完成会自动重置状态。
    5. 提供 close() 方法安全释放音频资源。
    """

    def __init__(self, publish_tts_done, logger, debug=False, volume_factor=2.5):
        """
        初始化 TTSHandler。
        
        Args:
            publish_tts_done: 回调函数，段落播放完成或首次接收音频时触发。
            logger: 日志对象。
            debug: 是否打印调试信息。
        """
        self.publish_tts_done = publish_tts_done
        self.log = logger
        self.debug = debug

        # 音频队列和缓存
        self.audio_queue = queue.Queue()       # 接收到的服务端 chunk
        self._pcm_buffer = deque()             # 已解码 PCM 队列

        # 控制事件
        self._stop_event = Event()             # 线程退出标志
        self._interrupt_event = Event()        # 打断播放标志

        # PyAudio 流对象
        self._stream = None
        self.p = None

        # 音频参数
        self.sample_width = 2
        self.channels = 1
        self.rate = 16000
        self.frames_per_write = 4096

        # 状态标记
        self.current_queue_done = False        # 当前段落是否播放完成
        self._first_chunk_received = False     # 是否首次接收到音频

        self.silent_mode = False  # 是否静默播放（不触发 publish_tts_done）

        self.volume_factor = volume_factor  # 默认音量倍率

        # 启动解码线程和播放线程
        threading.Thread(target=self._decode_loop, daemon=True).start()
        threading.Thread(target=self._playback_loop, daemon=True).start()

    def interrupt(self):
        """
        外部中断播放。
        功能：
        1. 设置 _interrupt_event，通知播放线程清空缓冲。
        2. 重置首次接收标志。
        """
        self._interrupt_event.set()
        self._first_chunk_received = False
        if self.debug:
            self.log.info("[TTSHandler] interrupt(): 播放中断标志已设定")

    def play_final_audio_stream(self, msg, isLast=False):
        """
        播放最后一句音频（静默模式，不触发 publish_tts_done）。
        """
        self.silent_mode = True
        try:
            self.play_audio_stream(msg, isLast=isLast)
        finally:
            self.silent_mode = False

    def play_audio_stream(self, msg, isLast=False):
        """
        接收服务端音频 chunk。

        Args:
            msg: 可以是 Base64 字符串或包含 data 属性的对象。
            isLast: 当前 chunk 是否为本段最后一帧。
        """
        if hasattr(msg, 'data'):
            msg_data = msg.data
        else:
            msg_data = msg
        self.audio_queue.put((msg_data, isLast))
        if self.debug:
            self.log.info(f"[TTSHandler] 收到 chunk, 长度={len(msg_data)}, isLast={isLast}")

    def _decode_chunk(self, chunk_bytes):
        """
        Base64 解码 PCM chunk。
        不去掉 WAV header，仅确保数据长度对齐 sample_width。
        """
        if isinstance(chunk_bytes, str):
            # 过滤掉非ASCII字符，确保Base64解码正常
            try:
                # 只保留ASCII字符
                chunk_bytes = ''.join(c for c in chunk_bytes if ord(c) < 128)
                chunk_bytes = base64.b64decode(chunk_bytes)
            except Exception as e:
                self.log.error(f"[TTSHandler] Base64 decode failed: {e}")
                return bytearray()
        if len(chunk_bytes) % self.sample_width != 0:
            chunk_bytes = chunk_bytes[:-(len(chunk_bytes) % self.sample_width)]
        return bytearray(chunk_bytes)

    def _decode_loop(self):
        """解码线程：从 audio_queue 获取 chunk，解码后放入 _pcm_buffer"""
        while not self._stop_event.is_set():
            if self._interrupt_event.is_set():
                # 清空队列和缓冲
                with self.audio_queue.mutex:
                    self.audio_queue.queue.clear()
                self._pcm_buffer.clear()
                self.current_queue_done = False
                self._interrupt_event.clear()
                self._first_chunk_received = False
                continue

            try:
                chunk, isLast = self.audio_queue.get(timeout=0.05)
            except queue.Empty:
                continue

            try:
                pcm_data = self._decode_chunk(chunk)
                if pcm_data:
                    self._pcm_buffer.append(pcm_data)

                    # 第一次接收到音频时触发回调
                    if not self._first_chunk_received:
                        self._first_chunk_received = True
                        if not self.silent_mode:
                            try:
                                self.publish_tts_done(1)
                                if self.debug:
                                    self.log.info("[TTSHandler] 首次接收到音频，触发 publish_tts_done(True)")
                            except Exception as e:
                                self.log.error(f"[TTSHandler] publish_tts_done error: {e}")
                        else:
                            if self.debug:
                                self.log.info("[TTSHandler] 静默模式：跳过 publish_tts_done(True)")

                    if self.debug:
                        self.log.info(f"[TTSHandler] 已接收第 {len(self._pcm_buffer)} 条 PCM 数据，isLast={isLast}")

            except Exception as e:
                self.log.error(f"[TTSHandler] decode error: {e}")

            if isLast:
                # 当前段播放完成，重置首次接收标志
                self.current_queue_done = True
                self._first_chunk_received = False

            self.audio_queue.task_done()

    def _get_device_index_by_name(self, p, name_substr="pulse", input=False):
        """
        在 PyAudio 中根据关键字模糊匹配设备索引，并打印匹配设备
        :param p: PyAudio 实例
        :param name_substr: 设备名称关键字（默认 "XFM"）
        :param input: True 查找输入设备，False 查找输出设备
        :return: 设备索引
        """
        name_substr = name_substr.lower()
        # for i in range(p.get_device_count()):
        #     info = p.get_device_info_by_index(i)
        #     dev_name = info['name'].lower()
        #     print(f"找到输出设备: {i} {info['name']}")

        for i in range(p.get_device_count()):
            info = p.get_device_info_by_index(i)
            dev_name = info['name'].lower()
            if input and info.get('maxInputChannels', 0) > 0 and name_substr in dev_name:
                print(f"找到输入设备: {i} {info['name']}")
                return i
            if not input and info.get('maxOutputChannels', 0) > 0 and name_substr in dev_name:
                print(f"找到输出设备: {i} {info['name']}")
                return i

        # 如果找不到，打印可用输入/输出设备，方便调试
        if input:
            print("可用输入设备：")
            for i in range(p.get_device_count()):
                info = p.get_device_info_by_index(i)
                if info['maxInputChannels'] > 0:
                    print(i, info['name'])
        else:
            print("可用输出设备：")
            for i in range(p.get_device_count()):
                info = p.get_device_info_by_index(i)
                if info['maxOutputChannels'] > 0:
                    print(i, info['name'])

        raise ValueError(f"No device found containing '{name_substr}'")

    def _playback_loop(self):
        """播放线程：从 _pcm_buffer 取出 PCM 数据写入 PyAudio"""
        self.p = pyaudio.PyAudio()

        #device_name = "pulse"  # M260C 输入关键字
        #device_index = self._get_device_index_by_name(self.p, device_name)

        self._stream = self.p.open(format=pyaudio.paInt16,
                                   channels=self.channels,
                                   rate=self.rate,
                                   output=True,
                                   #output_device_index=device_index,
                                   output_device_index=None,
                                   frames_per_buffer=self.frames_per_write)
        
        #self.log.info(f"[TTSHandler] 实际输出设备: {self.p.get_device_info_by_index(device_index)['name']}")

        # ----------------- 预填充缓冲 -----------------
        # 首先等待 _pcm_buffer 队列至少有一条数据，避免首帧 underrun
        while not self._pcm_buffer and not self._stop_event.is_set():
            time.sleep(0.005)

        if self._pcm_buffer:
            # 取出第一条 PCM 数据写入流，填充 ALSA 缓冲
            initial_chunk = self._pcm_buffer.popleft()
            initial_chunk = self._apply_volume(bytes(initial_chunk))
            try:
                self._stream.write(initial_chunk)
            except Exception as e:
                self.log.error(f"[TTSHandler] 初始缓冲写入 error: {e}")
        # -----------------------------------------------------

        while not self._stop_event.is_set():
            if self._interrupt_event.is_set():
                try:
                    # 立即停止当前播放并清空缓冲
                    if self._stream.is_active():
                        self._stream.stop_stream()
                        self._stream.start_stream()  # 保持流可写
                except Exception as e:
                    self.log.error(f"[TTSHandler] interrupt playback error: {e}")

                self._pcm_buffer.clear()
                self.current_queue_done = False
                self._interrupt_event.clear()
                continue

            if self._pcm_buffer:
                #chunk = self._pcm_buffer.popleft()
                chunk = self._pcm_buffer.popleft()
                chunk = self._apply_volume(bytes(chunk))  # ✅ 调整音量
                try:
                    #chunk = self.upsample_16k_to_32k(chunk)
                    self._stream.write(bytes(chunk), exception_on_underflow=False)
                except Exception as e:
                    self.log.error(f"[TTSHandler] playback write error: {e}")
            else:
                time.sleep(0.001)  # 空缓冲等待

        # 安全退出
        try:
            self._stream.stop_stream()
            self._stream.close()
        except Exception as e:
            self.log.error(f"[TTSHandler] stream close error: {e}")
        self.p.terminate()

    def close(self):
        """
        关闭 TTSHandler，释放音频资源。
        调用后，播放线程和解码线程都会退出。
        """
        self._stop_event.set()
        time.sleep(0.1)  # 等待线程退出
        if self._stream:
            try:
                self._stream.stop_stream()
                self._stream.close()
            except Exception as e:
                self.log.error(f"[TTSHandler] stream close error: {e}")
        if self.p:
            self.p.terminate()

    def set_volume(self, factor: float):
        """
        动态调整音量倍率。
        Args:
            factor: 倍率，例如 0.8（降低），1.5（提升）
        """
        self.volume_factor = max(0.5, min(factor, 3.0))  # 限制范围防止爆音
        self.log.info(f"[TTSHandler] 音量调整为 {self.volume_factor * 100:.0f}%")

    def _apply_volume(self, pcm_bytes: bytes) -> bytes:
        """对 PCM 16bit 音频进行音量放大或缩小"""
        if self.volume_factor == 1.0:
            return pcm_bytes
        try:
            pcm_array = np.frombuffer(pcm_bytes, dtype=np.int16)
            pcm_array = np.clip(pcm_array * self.volume_factor, -32768, 32767)
            return pcm_array.astype(np.int16).tobytes()
        except Exception as e:
            self.log.error(f"[TTSHandler] 音量调整失败: {e}")
            return pcm_bytes
    
    def adjust_volume(self, direction: str):
        """
        相对调整音量，每次增减 20%。
        Args:
            direction: "up" 或 "down"
        """
        step = 0.5
        old_volume = self.volume_factor

        if direction == "up":
            new_volume = self.volume_factor + step
        elif direction == "down":
            new_volume = self.volume_factor - step
        else:
            self.log.warning(f"[TTSHandler] 未知音量方向: {direction}")
            return

        # 调用现有 set_volume 做范围限制和日志
        self.set_volume(new_volume)
        self.log.info(f"[TTSHandler] 音量调整: {old_volume:.2f} -> {self.volume_factor:.2f} ({'↑' if direction == 'up' else '↓'})")

