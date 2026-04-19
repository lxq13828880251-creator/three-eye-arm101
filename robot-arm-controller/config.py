
import os

class Config:
    DOUBAO_API_KEY = os.environ.get('DOUBAO_API_KEY', '')
    DOUBAO_API_URL = 'https://ark.cn-beijing.volces.com/api/v3/chat/completions'
    
    VOLCENGINE_AK = 'ac22a8ee-05bc-46b0-b940-17fbf7311687'
    VOLCENGINE_SK = os.environ.get('VOLCENGINE_SK', '')
    VOLCENGINE_REGION = 'cn-north-1'
    
    SERIAL_PORT = 'COM3'
    SERIAL_BAUDRATE = 115200
    
    ROBOT_ARM_SERVOS = {
        'j1': 1,
        'j2': 2,
        'j3': 3,
        'j4': 4,
        'j5': 5,
        'j6': 6
    }
    
    CAMERA_INDEX = 0
    CAMERA_WIDTH = 640
    CAMERA_HEIGHT = 480
    
    MICROPHONE_RATE = 16000
    MICROPHONE_CHANNELS = 1
    MICROPHONE_CHUNK = 1024
    
    ENABLE_VISION = True
    ENABLE_SPEECH = True
    ENABLE_AUTO_EXECUTION = False
    
    USE_VOLCENGINE_ASR = False
    
    DEBUG_MODE = True
    
    @classmethod
    def get_servo_id(cls, servo_name):
        return cls.ROBOT_ARM_SERVOS.get(servo_name, 1)
