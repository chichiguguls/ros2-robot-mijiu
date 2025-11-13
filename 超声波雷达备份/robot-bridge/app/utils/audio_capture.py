# app/utils/audio_capture.py
import threading
import queue
import sounddevice as sd
import logging

logger = logging.getLogger(__name__)

class AudioCapture(threading.Thread):
    """
    音频采集线程
    - 将 PCM 数据放入队列
    - stop_event 控制停止
    - 队列满时丢弃最旧帧
    """
    def __init__(self, audio_queue: queue.Queue, stop_event: threading.Event,
                 samplerate: int = 16000, chunk: int = 1024, maxsize: int = 1000):
        super().__init__(daemon=True)
        self.audio_queue = audio_queue
        self.stop_event = stop_event
        self.samplerate = samplerate
        self.chunk = chunk
        self.maxsize = maxsize
        # 🔹 如果外部传的队列太小，重新初始化一个大队列
        if self.audio_queue.maxsize < self.maxsize:
            self.audio_queue = queue.Queue(maxsize=self.maxsize)

    def run(self):
        logger.info("[AudioCapture] Audio thread started")
        with sd.InputStream(
            channels=1,
            samplerate=self.samplerate,
            blocksize=self.chunk,
            dtype='int16'
        ) as stream:
            while not self.stop_event.is_set():
                # 🔹 read() 会自动阻塞，直到采集到 chunk 大小的数据
                data, overflowed = stream.read(self.chunk)

                if overflowed:
                    logger.warning("[AudioCapture] Input overflow")

                # try:
                #     self.audio_queue.put_nowait(data.tobytes())
                # except queue.Full:
                #     # 🔹 队列满时丢弃最旧的一帧，避免无限阻塞
                #     _ = self.audio_queue.get_nowait()
                #     self.audio_queue.put_nowait(data.tobytes())
                #     logger.warning(
                #         f"[AudioCapture] Audio queue full (size={self.audio_queue.qsize()}), dropping oldest frame"
                #     )
                while True:
                    try:
                        self.audio_queue.put_nowait(data.tobytes())
                        break
                    except queue.Full:
                        _ = self.audio_queue.get_nowait()

                # ❌ 删除了原来的 time.sleep(FRAME_DURATION)
                #    因为 stream.read() 已经是实时阻塞获取音频，不需要再 sleep

        logger.info("[AudioCapture] Audio thread stopped")
