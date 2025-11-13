# vad_asr.py
# VAD + 科大讯飞 ASR 流式接入 + 语义结束判断
# 依赖: sounddevice websocket-client numpy webrtcvad

import time
import threading
import json
import base64
import hashlib
import hmac
from datetime import datetime
from time import mktime
from urllib.parse import urlencode
from wsgiref.handlers import format_date_time
from queue import Queue, Empty
from collections import deque
import pyaudio
#from voice_node.vad_asr import VADASRController
import websocket
import ssl
import numpy as np
import sounddevice as sd
import webrtcvad
from app import xfy_cfg

# --------- 请把你的讯飞凭证填在下面（或通过外部注入） ----------
APPID = xfy_cfg["api_id"]
API_SECRET = xfy_cfg["api_secret"]
API_KEY = xfy_cfg["api_key"]
# -----------------------------------------------------------------
SAMPLE_RATE = 16000
CHANNELS = 1

# 与示例 demo 对齐：发送 40ms 为一帧（1280 bytes for int16@16k）
ASR_SEND_FRAME_MS = 40
ASR_SEND_FRAME_BYTES = int(SAMPLE_RATE * (ASR_SEND_FRAME_MS/1000.0) * 2)  # int16 -> 2 bytes/sample

# VAD 使用 20ms 判定粒度（webrtcvad 支持 10/20/30ms）
VAD_FRAME_MS = 20
VAD_FRAME_BYTES = int(SAMPLE_RATE * (VAD_FRAME_MS/1000.0) * 2)

# Xunfei status constants (来自 demo)
STATUS_FIRST_FRAME = 0
STATUS_CONTINUE_FRAME = 1
STATUS_LAST_FRAME = 2

# ----------------- XunfeiASR (基于你提供的 demo, 我在 on_message 增加回调) -----------
class XunfeiASR:
    def __init__(self, app_id, api_key, api_secret, on_result_callback=None):
        self.app_id = app_id
        self.api_key = api_key
        self.api_secret = api_secret
        self.ws = None
        self.audio_queue = Queue(maxsize=3000)
        self.is_recording = False
        self.is_connected = False
        self.frame_status = STATUS_FIRST_FRAME
        self.on_result_callback = on_result_callback  # callback(text:str, is_final:bool)

        # 保持和 demo 中一样的 iat_params（需要时可扩展）
        self.iat_params = {
            "domain": "slm",
            "language": "zh_cn",
            "accent": "mandarin",
            "dwa": "wpgs",
            "result": {
                "encoding": "utf8",
                "compress": "raw",
                "format": "plain"
            }
        }

    def create_url(self):
        url = 'wss://iat.xf-yun.com/v1'
        now = datetime.now()
        date = format_date_time(mktime(now.timetuple()))
        signature_origin = "host: " + "iat.xf-yun.com" + "\n"
        signature_origin += "date: " + date + "\n"
        signature_origin += "GET " + "/v1 " + "HTTP/1.1"
        signature_sha = hmac.new(
            self.api_secret.encode('utf-8'),
            signature_origin.encode('utf-8'),
            digestmod=hashlib.sha256
        ).digest()
        signature_sha = base64.b64encode(signature_sha).decode('utf-8')
        authorization_origin = 'api_key="%s", algorithm="hmac-sha256", headers="host date request-line", signature="%s"' % (
            self.api_key, signature_sha
        )
        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode('utf-8')
        v = {
            "authorization": authorization,
            "date": date,
            "host": "iat.xf-yun.com"
        }
        url = url + '?' + urlencode(v)
        return url

    # websocket callbacks
    def on_message(self, ws, message):
        try:
            message = json.loads(message)
            header = message.get("header", {})
            code = header.get("code", -1)
            status = header.get("status", 0)

            if code != 0:
                # 非 0 表示错误，回调错误处理（把空字符串当错误回调也好）
                if self.on_result_callback:
                    self.on_result_callback("", True, error=message)
                ws.close()
                return

            payload = message.get("payload")
            if payload:
                # demo: payload.result.text 为 base64 编码的 JSON 字符串
                text_b64 = payload["result"]["text"]
                text_json = json.loads(base64.b64decode(text_b64).decode("utf8"))
                text_ws = text_json.get('ws', [])
                result = ''
                for seg in text_ws:
                    for cw in seg.get("cw", []):
                        result += cw.get("w", "")
                result = result.strip()
                if result:
                    is_final = (status == STATUS_LAST_FRAME)
                    # 回调： text, is_final, error(None)
                    if self.on_result_callback:
                        self.on_result_callback(result, is_final, error=None)

            if status == STATUS_LAST_FRAME:
                # demo 中会在最后一帧关闭 websocket
                ws.close()

        except Exception as e:
            # 回调异常
            if self.on_result_callback:
                self.on_result_callback("", True, error=str(e))

    def on_error(self, ws, error):
        self.is_connected = False
        if self.on_result_callback:
            self.on_result_callback("", True, error=error)

    def on_close(self, ws, close_status_code, close_msg):
        self.is_connected = False

    def on_open(self, ws):
        self.is_connected = True
        self.frame_status = STATUS_FIRST_FRAME
        threading.Thread(target=self.send_audio_thread, daemon=True).start()

    def send_audio_thread(self):
        while self.is_connected:
            try:
                audio_data = self.audio_queue.get(timeout=1.0)
                if audio_data is None:
                    # 最后一帧标记
                    self.frame_status = STATUS_LAST_FRAME
                    audio_data = b''

                audio_base64 = base64.b64encode(audio_data).decode('utf-8')

                message = None

                if self.frame_status == STATUS_FIRST_FRAME:
                    message = {
                        "header": {"status": STATUS_FIRST_FRAME, "app_id": self.app_id},
                        "parameter": {"iat": self.iat_params},
                        "payload": {"audio": {"audio": audio_base64, "sample_rate": SAMPLE_RATE, "encoding": "raw"}}
                    }
                    self.frame_status = STATUS_CONTINUE_FRAME

                elif self.frame_status == STATUS_CONTINUE_FRAME:
                    message = {
                        "header": {"status": STATUS_CONTINUE_FRAME, "app_id": self.app_id},
                        "parameter": {"iat": self.iat_params},
                        "payload": {"audio": {"audio": audio_base64, "sample_rate": SAMPLE_RATE, "encoding": "raw"}}
                    }

                elif self.frame_status == STATUS_LAST_FRAME:
                    message = {
                        "header": {"status": STATUS_LAST_FRAME, "app_id": self.app_id},
                        "parameter": {"iat": self.iat_params},
                        "payload": {"audio": {"audio": audio_base64, "sample_rate": SAMPLE_RATE, "encoding": "raw"}}
                    }
                    # 发送最后一帧后退出循环（并关 ws）
                    if self.ws is not None:
                        self.ws.send(json.dumps(message))
                    break
                if self.ws is not None:
                    self.ws.send(json.dumps(message))
                    time.sleep(ASR_SEND_FRAME_MS / 1000.0)

            except Empty:
                continue
            except Exception as e:
                # 出错则中断
                if self.on_result_callback:
                    self.on_result_callback("", True, error=str(e))
                break

    # 外部接口
    def connect(self, timeout=10.0):
        try:
            url = self.create_url()
            self.ws = websocket.WebSocketApp(
                url,
                on_message=self.on_message,
                on_error=self.on_error,
                on_close=self.on_close
            )
            self.ws.on_open = self.on_open
            threading.Thread(target=self.ws.run_forever, kwargs={"sslopt": {"cert_reqs": ssl.CERT_NONE}}, daemon=True).start()
            # wait
            t = 0.0
            while not self.is_connected and t < timeout:
                time.sleep(0.1)
                t += 0.1
            if not self.is_connected:
                raise RuntimeError("XunfeiASR connect timeout")
        except Exception as e:
            raise

    def add_audio_data(self, audio_bytes):
        # 非阻塞放入队列（队列满则丢弃，避免阻塞音频线程）
        if self.ws is None or not self.is_connected:
            return  # 避免发送到无效 ws
        try:
            self.audio_queue.put_nowait(audio_bytes)
        except:
            pass
    def stop_recognition(self):
        # 发送 None 表示最后一帧，然后 close 会在 send_audio_thread 后发生
        try:
            self.add_audio_data(None)
            # give some time to flush
            time.sleep(0.2)
            if self.ws:
                try:
                    self.ws.close()
                except:
                    pass
        finally:
            self.is_connected = False

# ----------------- VAD + 管理器 -----------------
class VADASRController:
    """
    VAD + XunfeiASR 管理器
    on_result_callback(text:str, is_final:bool, error=None)
    """
    def __init__(self, on_result_callback,publish_awake_flag, appid=APPID, apikey=API_KEY, apisecret=API_SECRET,
                    vad_mode=2,            # webrtcvad 的激进等级，0~3
                                        # 0: 最宽松，容易检测到语音，但可能误报噪音
                                        # 3: 最严格，噪音少误报，但可能漏掉轻声语音
                    eos_silence_ms=800,    # 连续静音达到这个毫秒数，判定为一句话结束（end-of-speech）
                                        # 影响识别的断句及时性，数值越大，句尾响应越慢，但更稳
                    min_speech_ms=400,     # 最短语音长度（毫秒），小于此长度的音频不会被当作有效语音
                                        # 避免误触发短促杂音
                    history=4,              # 计算滑动平均语音概率时，使用的帧数
                                        # 用于平滑 VAD 判定，防止瞬间噪声触发
                    rms_threshold=0.01,     # RMS 静音判定初始阈值（归一化 0~1）
                                        # 影响轻声语音能否被检测到
                    rms_history_len=15,     # 自适应 RMS 历史长度，用于估算背景噪声水平
                                        # 数值越大，对环境噪声变化响应越慢
                    rms_margin=0.01         # RMS 阈值的 margin，表示背景 RMS + margin 作为判定语音的门槛
                                        # 数值越大，更容易把轻声判为静音，越小则更灵敏
                                        ):
        self.on_result = on_result_callback
        self.appid = appid
        self.apikey = apikey
        self.apisecret = apisecret

        # VAD
        self.vad = webrtcvad.Vad(vad_mode)  # agressiveness 0..3
        self.eos_silence_ms = eos_silence_ms
        self.min_speech_ms = min_speech_ms
        self.rms_threshold = rms_threshold

        # 状态
        self._running = False
        self._audio_queue = Queue(maxsize=3000)  # audio bytes from sounddevice
        self._proc_thread = None

        # ASR （实例化时不立即 connect，等实际有语音时）
        self._asr = None
        self._asr_lock = threading.Lock()
        self._speech_detected = False
        self._last_voice_ts = 0.0

        # internal buffer for VAD and ASR sending
        self._send_buffer = bytearray()
        self._vad_silence_frames = 0
        self._speech_frames = 0

        # sounddevice stream handle
        self._stream = None

        self.history = deque(maxlen=int(1000 / 20))  # 最近1秒的帧（50帧）
        self.rms_history = deque(maxlen=rms_history_len)  # 自适应 RMS 队列
        self.rms_margin = rms_margin

        self.publish_awake_flag = publish_awake_flag  # 段落播放完成回调

        self._asr_connecting = False  # 🔹 提前声明，类型检查器不会报错

    # ---------- 音频采集线程回调 ----------
    def _pyaudio_callback(self, in_data, frame_count, time_info, status):
        """
        PyAudio 回调
        in_data: bytes
        frame_count: int
        """
        if status:
            pass  # 不要 print 影响性能

        try:
            is_speech = self.vad.is_speech(in_data, SAMPLE_RATE)
            self.history.append(1 if is_speech else 0)
            # 直接把 PCM16 bytes 放入队列
            self._audio_queue.put_nowait(in_data)
        except:
            self.history.append(0)
            # 队列满丢帧
            pass

        return (None, pyaudio.paContinue)
    
    def _get_device_index_by_name(self, p, name_substr="pulse", input=True):
        """
        在 PyAudio 中根据关键字模糊匹配设备索引，并打印匹配设备
        :param p: PyAudio 实例
        :param name_substr: 设备名称关键字（默认 "XFM"）
        :param input: True 查找输入设备，False 查找输出设备
        :return: 设备索引
        """
        name_substr = name_substr.lower()

        # for i in range(p.get_device_count()):
        #     print(p.get_device_info_by_index(i))

        for i in range(p.get_device_count()):
            info = p.get_device_info_by_index(i)
            dev_name = info['name'].lower()
            if input and info.get('maxInputChannels', 0) > 0 and name_substr in dev_name:
                #print(f"找到输入设备: {i} {info['name']}")
                return i
            if not input and info.get('maxOutputChannels', 0) > 0 and name_substr in dev_name:
                #print(f"找到输出设备: {i} {info['name']}")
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


    # ---------- 启动与停止 ----------
    def start_listening(self, device_name="mic_aec"):
        if self._running:
            return
        self._running = True
        self._proc_thread_running = True

        # -------- 在开始检测时就新建 ASR --------
        with self._asr_lock:
            if self._asr:
                try:
                    self._asr.stop_recognition()
                except:
                    pass
                self._asr = None
            self._asr = XunfeiASR(
                self.appid, self.apikey, self.apisecret,
                on_result_callback=self._internal_asr_callback
            )
            try:
                self._asr.connect()
            except Exception as e:
                self.on_result("", True, error=str(e))
                self._asr = None

        # 启动处理线程
        self._proc_thread = threading.Thread(target=self._processing_loop, daemon=True)
        self._proc_thread.start()

        # ---------- PyAudio 初始化 ----------
        self._pyaudio = pyaudio.PyAudio()
        print(self._pyaudio.get_host_api_info_by_index(0))
        # input_index = None
        # for i in range(self._pyaudio.get_device_count()):
        #     dev = self._pyaudio.get_device_info_by_index(i)
        #     if device_name in dev['name']: # type: ignore
        #         input_index = i
        #         break
        # if input_index is None:
        #     raise RuntimeError(f"未找到输入设备: {device_name}")
        #device_index = self.get_best_input_device()
        # 打开流


        #device_name = "pulse"  # M260C 输入关键字
        #device_index = self._get_device_index_by_name(self._pyaudio, device_name)
        try:
            
            self._stream = self._pyaudio.open(
                rate=16000,  
                channels=1,
                format=pyaudio.paInt16,
                input=True,
                #input_device_index=device_index,
                input_device_index=None,
                frames_per_buffer=int(16000 * 0.02),  # 20ms 帧
                stream_callback=self._pyaudio_callback
            )
            self._stream.start_stream()
        except Exception as e:
            self._running = False
            self._proc_thread_running = False
            raise

    def stop_listening(self):
        self._running = False

        # 停止 PyAudio
        try:
            if self._stream:
                self._stream.stop_stream()
                self._stream.close()
                self._stream = None
            if hasattr(self, "_pyaudio"):
                self._pyaudio.terminate()
        except:
            pass

        # 停止 ASR
        with self._asr_lock:
            if self._asr:
                try:
                    if self._asr.is_connected:
                        self._asr.stop_recognition()
                    self._asr = None
                except:
                    self._asr = None

        # 等待处理线程退出
        if self._proc_thread:
            self._proc_thread.join(timeout=1.0)
            self._proc_thread = None
        self._proc_thread_running = False

        # 清空音频队列
        while not self._audio_queue.empty():
            try:
                self._audio_queue.get_nowait()
            except:
                break
    
    # def is_silence(self, audio_bytes: bytes, speech_ratio_threshold: float = 1.2, sample_rate: int = SAMPLE_RATE) -> bool:
    #     """检测最近一段时间是否静音"""
    #     if not self.history:
    #         return True
    #     speech_ratio = sum(self.history) / len(self.history)
    #     return speech_ratio < speech_ratio_threshold

    def is_silence(self, audio_bytes: bytes, speech_ratio_threshold: float = 0.15, sample_rate: int = SAMPLE_RATE) -> bool:
        """
        判断当前帧是否为静音。
        - 使用 webrtcvad 判定每个 20ms 帧
        - 使用历史平均平滑，避免短暂停顿被误判为静音
        - 返回 True 表示静音
        """
        if not audio_bytes:
            return True
        try:
            pcm = np.frombuffer(audio_bytes, dtype=np.int16)
            if pcm.size == 0:
                return True

            frame_ms = 20
            bytes_per_frame = int(sample_rate * frame_ms / 1000) * 2
            frames = [
                audio_bytes[i:i+bytes_per_frame]
                for i in range(0, len(audio_bytes), bytes_per_frame)
                if len(audio_bytes[i:i+bytes_per_frame]) == bytes_per_frame
            ]
            if not frames:
                return True

            # 当前语音比例（短时窗口）
            speech_frames = sum(1 for f in frames if self.vad.is_speech(f, sample_rate))
            speech_ratio = speech_frames / len(frames)

            # 加入滑动历史，长度一般 10~20 比较稳
            self.history.append(speech_ratio)
            avg_speech_ratio = float(np.mean(list(self.history)))

            # 平滑判定（历史均值 > 阈值 => 有声）
            has_voice = avg_speech_ratio >= speech_ratio_threshold
            return not has_voice

        except Exception as e:
            print(f"[ASRClient] _is_silence(VAD) 异常: {e}")
            return False  # 异常时保守策略：认为有人声


    def _processing_loop(self):
        """
        核心识别循环：
        - 从队列取音频
        - 每 240ms 打包发送
        - 定时 flush 残余数据
        - 动态静音检测 + 全局 15s 超时重置
        """

        def ensure_asr_connected():
            """确保 ASR WebSocket 连接可用"""
            with self._asr_lock:
                if getattr(self, "_asr_connecting", False):
                    return self._asr is not None and self._asr.is_connected
                self._asr_connecting = True
                try:
                    if self._asr is None or not self._asr.is_connected:
                        self._asr = XunfeiASR(
                            self.appid, self.apikey, self.apisecret,
                            on_result_callback=self._internal_asr_callback
                        )
                        try:
                            self._asr.connect()
                        except Exception as e:
                            self.on_result("", True, error=str(e))
                            self._asr = None
                            return False
                    return True
                finally:
                    self._asr_connecting = False

        # 初始化状态
        self._last_voice_ts_global = time.time()
        buf = bytearray()
        send_buffer = bytearray()
        frame_ms = 20
        bytes_per_frame = int(SAMPLE_RATE * frame_ms / 1000) * 2
        frames_per_send = 8          # 每次发送 240ms
        last_flush_time = time.time()
        flush_interval = 0.2         # 定时 flush 200ms
        silence_timeout = 15.0       # 全局静音超时 15s

        while self._running:
            now = time.time()

            # --- 1️⃣ 全局超时检测 ---
            if (now - self._last_voice_ts_global) > silence_timeout:
                with self._asr_lock:
                    if self._asr:
                        try:
                            self.publish_awake_flag(0)
                            print("[ASRClient] 全局静音超时 15s，ASR 重置")
                        except:
                            pass
                        self._asr = None
                # 重置所有状态
                self._speech_detected = False
                self._send_buffer = bytearray()
                self._vad_silence_frames = 0
                self._speech_frames = 0
                self.history.clear()
                self._last_voice_ts_global = now
                continue

            # --- 2️⃣ 从队列取音频 ---
            try:
                chunk = self._audio_queue.get(timeout=0.05)
                if chunk:
                    buf.extend(chunk)
            except Empty:
                time.sleep(0.003)
                pass

            # --- 3️⃣ 按帧拆分、做VAD、累计 ---
            while len(buf) >= bytes_per_frame:
                frame = bytes(buf[:bytes_per_frame])
                del buf[:bytes_per_frame]

                # 调用平滑静音检测
                is_speech = not self.is_silence(frame, speech_ratio_threshold=0.5)

                if is_speech:
                    self._speech_frames += 1
                    self._last_voice_ts_global = now
                else:
                    self._vad_silence_frames += 1

                send_buffer.extend(frame)

                # 发送条件：累计240ms
                if len(send_buffer) >= bytes_per_frame * frames_per_send:
                    if ensure_asr_connected():
                        with self._asr_lock:
                            if self._asr and self._asr.is_connected:
                                self._asr.add_audio_data(bytes(send_buffer))
                    send_buffer = bytearray()
                    last_flush_time = time.time()

            # --- 4️⃣ 定时 flush 残余帧 ---
            now = time.time()
            if send_buffer and (now - last_flush_time) >= flush_interval:
                if ensure_asr_connected():
                    with self._asr_lock:
                        if self._asr and self._asr.is_connected:
                            self._asr.add_audio_data(bytes(send_buffer))
                send_buffer = bytearray()
                last_flush_time = now

            # --- 5️⃣ 小休眠避免空转 ---
            if len(buf) < bytes_per_frame:
                time.sleep(0.003)


    def close(self):
        self.is_connected = False
        if self.ws:
            try:
                self.ws.close()
            except:
                pass
        self.ws = None

    # ---------- 内部 ASR 回调：把文本送给外部 on_result（并做语义判断） ----------
    def _internal_asr_callback(self, text, is_final, error=None):
        """
        XunfeiASR 在子线程的 websocket 回调线程中调用这个函数。
        我们在这里应用简单的“语义判断”启发式规则，然后把结果发给上层 on_result 回调。
        """
        if error:
            # 直接把 error 向上暴露
            try:
                print("错误，：", error)
                self.on_result("", True, error=error)
            except Exception:
                pass
            return

        if not text:
            return

        # 如果 is_final 为 True（ASR 返回尾点），直接把最终结果发出
        if is_final:
            try:
                self.on_result(text, True, error=None)
            except Exception:
                pass
            return

        try:
            self.on_result(text, False, error=None)
        except Exception:
            pass

