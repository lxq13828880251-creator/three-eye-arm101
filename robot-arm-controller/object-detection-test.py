
import cv2
import numpy as np
import json

class ObjectDetector:
    """简单的物体检测器（基于颜色和形状）"""
    
    def __init__(self):
        self.color_ranges = {
            'red': [(0, 100, 100), (10, 255, 255)],
            'green': [(40, 50, 50), (80, 255, 255)],
            'blue': [(100, 50, 50), (130, 255, 255)],
            'yellow': [(20, 100, 100), (40, 255, 255)],
        }
    
    def detect_by_color(self, frame, color_name='red'):
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        if color_name not in self.color_ranges:
            return None, frame
        
        lower, upper = self.color_ranges[color_name]
        mask = cv2.inRange(hsv, np.array(lower), np.array(upper))
        
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        result_frame = frame.copy()
        detected_objects = []
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 500:
                x, y, w, h = cv2.boundingRect(contour)
                center_x = x + w // 2
                center_y = y + h // 2
                
                detected_objects.append({
                    'name': color_name,
                    'x': center_x,
                    'y': center_y,
                    'width': w,
                    'height': h,
                    'area': area
                })
                
                cv2.rectangle(result_frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cv2.circle(result_frame, (center_x, center_y), 5, (0, 0, 255), -1)
                cv2.putText(result_frame, f'{color_name} ({center_x},{center_y})', 
                           (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        return detected_objects, result_frame

def test_object_detection():
    print('=' * 60)
    print('  物体检测测试工具')
    print('=' * 60)
    
    detector = ObjectDetector()
    
    print('\n正在启动摄像头...')
    caps = []
    camera_indices = [0, 1, 2]
    
    for idx in camera_indices:
        cap = cv2.VideoCapture(idx)
        if cap.isOpened():
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            caps.append((idx, cap))
            print(f'  摄像头 {idx} 已启动')
    
    if len(caps) == 0:
        print('  没有摄像头可用！')
        return
    
    print('\n控制说明：')
    print('  R - 检测红色物体')
    print('  G - 检测绿色物体')
    print('  B - 检测蓝色物体')
    print('  Y - 检测黄色物体')
    print('  ESC - 退出')
    print('\n开始检测...')
    
    current_color = 'red'
    
    while True:
        all_frames = []
        all_detections = {}
        
        for idx, cap in caps:
            ret, frame = cap.read()
            if ret:
                objects, result_frame = detector.detect_by_color(frame, current_color)
                
                cam_name = ''
                if idx == 0:
                    cam_name = 'Left (0)'
                elif idx == 1:
                    cam_name = 'Center (1)'
                elif idx == 2:
                    cam_name = 'Right (2)'
                
                cv2.putText(result_frame, cam_name, (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
                
                all_frames.append(result_frame)
                if objects:
                    all_detections[idx] = objects
        
        if len(all_frames) >= 3:
            row1 = cv2.hconcat(all_frames[:2])
            h, w = all_frames[0].shape[:2]
            padding = (row1.shape[1] - w) // 2
            frame3 = cv2.copyMakeBorder(all_frames[2], 0, 0, padding, padding, 
                                        cv2.BORDER_CONSTANT, value=(0, 0, 0))
            combined = cv2.vconcat([row1, frame3])
            
            cv2.putText(combined, f'Detecting: {current_color.upper()}', 
                       (10, combined.shape[0] - 20), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
            
            cv2.imshow('Object Detection Test', combined)
        
        key = cv2.waitKey(1) & 0xFF
        if key == 27:
            break
        elif key == ord('r') or key == ord('R'):
            current_color = 'red'
            print('\n切换到红色检测')
        elif key == ord('g') or key == ord('G'):
            current_color = 'green'
            print('\n切换到绿色检测')
        elif key == ord('b') or key == ord('B'):
            current_color = 'blue'
            print('\n切换到蓝色检测')
        elif key == ord('y') or key == ord('Y'):
            current_color = 'yellow'
            print('\n切换到黄色检测')
    
    for idx, cap in caps:
        cap.release()
    cv2.destroyAllWindows()
    print('\n测试完成！')

if __name__ == '__main__':
    test_object_detection()

