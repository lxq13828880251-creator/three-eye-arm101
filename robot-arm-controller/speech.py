
import tempfile
import os
from config import Config
from doubao_api import DoubaoAPI

try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False
    print('注意: speech_recognition 库未安装，语音识别功能将受限')

try:
    import pyaudio
    import wave
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False
    print('注意: pyaudio 库未安装，录音功能将受限')

VOLCENGINE_AVAILABLE = False
try:
    import volcengine
    VOLCENGINE_AVAILABLE = True
except ImportError:
    print('注意: volcengine 库未安装，火山引擎 ASR 功能将受限')

class SpeechSystem:
    def __init__(self):
        self.api = DoubaoAPI()
        self.enabled = Config.ENABLE_SPEECH
        self.audio = None
        self.stream = None
        self.recognizer = None
        self.asr_client = None
        
        if SPEECH_RECOGNITION_AVAILABLE:
            self.recognizer = sr.Recognizer()
        
        if Config.USE_VOLCENGINE_ASR and VOLCENGINE_AVAILABLE:
            self._init_volcengine()
    
    def _init_volcengine(self):
        try:
            from volcengine.asr.asr_service import AsrService
            self.asr_client = AsrService(
                region=Config.VOLCENGINE_REGION,
                ak=Config.VOLCENGINE_AK,
                sk=Config.VOLCENGINE_SK
            )
            print('火山引擎 ASR 初始化成功')
        except Exception as e:
            print(f'火山引擎 ASR 初始化失败: {e}')
            self.asr_client = None
    
    def start_listening(self):
        if not self.enabled:
            print('语音系统已禁用')
            return None
        
        if Config.USE_VOLCENGINE_ASR and self.asr_client:
            return self._start_listening_volcengine()
        else:
            return self._start_listening_google()
    
    def _start_listening_google(self):
        if not SPEECH_RECOGNITION_AVAILABLE:
            print('speech_recognition 库未安装')
            return None
        
        try:
            with sr.Microphone(sample_rate=Config.MICROPHONE_RATE) as source:
                print('正在听...请说话')
                self.recognizer.adjust_for_ambient_noise(source)
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                print('录音完成，正在识别...')
                
                try:
                    text = self.recognizer.recognize_google(audio, language='zh-CN')
                    print(f'识别结果: {text}')
                    return text
                except sr.UnknownValueError:
                    print('无法理解音频')
                    return None
                except sr.RequestError as e:
                    print(f'Google Speech Recognition 服务错误: {e}')
                    return None
                    
        except Exception as e:
            print(f'监听失败: {e}')
            return None
    
    def _start_listening_volcengine(self):
        if not PYAUDIO_AVAILABLE:
            print('pyaudio 库未安装')
            return None
        
        try:
            audio_file = self.record_audio(duration=5)
            if not audio_file:
                return None
            
            text = self._recognize_volcengine(audio_file)
            
            try:
                os.unlink(audio_file)
            except:
                pass
            
            return text
        except Exception as e:
            print(f'火山引擎监听失败: {e}')
            return None
    
    def _recognize_volcengine(self, audio_file):
        try:
            audio_bytes = self._convert_audio(audio_file)
            
            resp = self.asr_client.create_short(
                audio=audio_bytes,
                language='zh-CN',
                sample_rate=Config.MICROPHONE_RATE
            )
            
            text = resp.get('result', {}).get('text', '')
            print(f'火山引擎识别结果: {text}')
            return text
        except Exception as e:
            print(f'火山引擎识别失败: {e}')
            return None
    
    def _convert_audio(self, input_path):
        import librosa
        import numpy as np
        y, sr = librosa.load(input_path, sr=None)
        y_16k = librosa.resample(y, orig_sr=sr, target_sr=Config.MICROPHONE_RATE)
        return y_16k.astype('int16').tobytes()
    
    def record_audio(self, duration=5):
        if not self.enabled:
            return None
        
        if not PYAUDIO_AVAILABLE:
            print('pyaudio 库未安装')
            return None
        
        try:
            self.audio = pyaudio.PyAudio()
            
            stream = self.audio.open(
                format=pyaudio.paInt16,
                channels=Config.MICROPHONE_CHANNELS,
                rate=Config.MICROPHONE_RATE,
                input=True,
                frames_per_buffer=Config.MICROPHONE_CHUNK
            )
            
            print(f'录音中...({duration}秒)')
            frames = []
            
            for _ in range(int(Config.MICROPHONE_RATE / Config.MICROPHONE_CHUNK * duration)):
                data = stream.read(Config.MICROPHONE_CHUNK)
                frames.append(data)
            
            stream.stop_stream()
            stream.close()
            self.audio.terminate()
            
            temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
            wf = wave.open(temp_file.name, 'wb')
            wf.setnchannels(Config.MICROPHONE_CHANNELS)
            wf.setsampwidth(self.audio.get_sample_size(pyaudio.paInt16))
            wf.setframerate(Config.MICROPHONE_RATE)
            wf.writeframes(b''.join(frames))
            wf.close()
            
            print(f'录音已保存到: {temp_file.name}')
            return temp_file.name
            
        except Exception as e:
            print(f'录音失败: {e}')
            return None
    
    def recognize_command(self, context=''):
        text = self.start_listening()
        if not text:
            return None
        
        try:
            command = self.api.recognize_speech(text, context)
            return command
        except Exception as e:
            print(f'命令识别失败: {e}')
            return None
