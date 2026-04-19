
import base64
from config import Config
from doubao_api import DoubaoAPI

try:
    import cv2
    import numpy as np
    OPENCV_AVAILABLE = True
except ImportError:
    OPENCV_AVAILABLE = False
    print('注意: opencv-python 库未安装，视觉功能将受限')

class VisionSystem:
    def __init__(self):
        self.caps = {}
        self.api = DoubaoAPI()
        self.enabled = Config.ENABLE_VISION
    
    def list_cameras(self):
        if not OPENCV_AVAILABLE:
            return []
        
        cameras = []
        for i in range(10):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                cameras.append(i)
                cap.release()
        return cameras
    
    def start_camera(self, camera_index=0):
        if not self.enabled:
            print('视觉系统已禁用')
            return False
        
        if not OPENCV_AVAILABLE:
            print('opencv-python 库未安装')
            return False
        
        if camera_index in self.caps:
            print(f'摄像头 {camera_index} 已启动')
            return True
        
        try:
            cap = cv2.VideoCapture(camera_index)
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, Config.CAMERA_WIDTH)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, Config.CAMERA_HEIGHT)
            
            if cap.isOpened():
                self.caps[camera_index] = cap
                print(f'摄像头 {camera_index} 已启动')
                return True
            else:
                print(f'无法打开摄像头 {camera_index}')
                return False
        except Exception as e:
            print(f'启动摄像头 {camera_index} 失败: {e}')
            return False
    
    def stop_camera(self, camera_index=0):
        if camera_index in self.caps:
            self.caps[camera_index].release()
            del self.caps[camera_index]
            print(f'摄像头 {camera_index} 已关闭')
    
    def stop_all_cameras(self):
        for camera_index in list(self.caps.keys()):
            self.stop_camera(camera_index)
    
    def capture_frame(self, camera_index=0):
        if not OPENCV_AVAILABLE:
            return None
        
        if camera_index not in self.caps:
            return None
        
        ret, frame = self.caps[camera_index].read()
        if ret:
            return frame
        return None
    
    def frame_to_base64(self, frame):
        if not OPENCV_AVAILABLE:
            return None
        
        _, buffer = cv2.imencode('.jpg', frame)
        return base64.b64encode(buffer).decode('utf-8')
    
    def analyze_scene(self, camera_index=0, prompt='请描述这张图片中的内容，识别物体的位置和种类'):
        if not self.enabled:
            return None
        
        if not OPENCV_AVAILABLE:
            print('opencv-python 库未安装')
            return None
        
        frame = self.capture_frame(camera_index)
        if frame is None:
            print('无法捕获图像')
            return None
        
        try:
            image_base64 = self.frame_to_base64(frame)
            result = self.api.analyze_image(image_base64, prompt)
            return result
        except Exception as e:
            print(f'图像分析失败: {e}')
            return None
    
    def detect_objects(self, camera_index=0):
        prompt = '''请识别图片中的物体，并返回 JSON 格式的结果，包含：
- objects: 物体列表，每个物体包含 name（名称）和 position（位置描述）
- scene: 场景描述

只返回 JSON，不要其他内容。'''
        return self.analyze_scene(camera_index, prompt)
    
    def show_preview(self, camera_index=0, window_name='Camera Preview'):
        if not OPENCV_AVAILABLE:
            return
        
        if camera_index not in self.caps:
            return
        
        frame = self.capture_frame(camera_index)
        if frame is not None:
            cv2.imshow(window_name, frame)
            cv2.waitKey(1)
