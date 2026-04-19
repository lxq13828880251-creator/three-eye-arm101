
import cv2
import numpy as np

class SimpleObjectDetector:
    """简化版物体检测器"""
    
    def __init__(self):
        self.color_ranges = {
            'red': [(0, 120, 70), (10, 255, 255)],
            'red2': [(170, 120, 70), (180, 255, 255)],
            'green': [(35, 50, 50), (85, 255, 255)],
            'blue': [(90, 50, 50), (130, 255, 255)],
            'yellow': [(20, 100, 100), (40, 255, 255)],
        }
    
    def detect(self, frame, color_name='red'):
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        if color_name not in self.color_ranges:
            return [], frame
        
        mask = None
        if color_name == 'red':
            lower1, upper1 = self.color_ranges['red']
            lower2, upper2 = self.color_ranges['red2']
            mask1 = cv2.inRange(hsv, np.array(lower1), np.array(upper1))
            mask2 = cv2.inRange(hsv, np.array(lower2), np.array(upper2))
            mask = cv2.bitwise_or(mask1, mask2)
        else:
            lower, upper = self.color_ranges[color_name]
            mask = cv2.inRange(hsv, np.array(lower), np.array(upper))
        
        kernel = np.ones((3, 3), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        result_frame = frame.copy()
        detected = []
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 300:
                x, y, w, h = cv2.boundingRect(contour)
                cx = x + w // 2
                cy = y + h // 2
                
                detected.append({
                    'x': cx,
                    'y': cy,
                    'w': w,
                    'h': h
                })
                
                cv2.rectangle(result_frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cv2.circle(result_frame, (cx, cy), 5, (0, 0, 255), -1)
                cv2.putText(result_frame, f'({cx},{cy})', 
                           (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
        
        return detected, result_frame, mask

def main():
    print('=' * 60)
    print('  简化版物体检测测试')
    print('=' * 60)
    
    print('\n正在启动摄像头 0, 1, 2...')
    
    caps = []
    for i in [0, 1, 2]:
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            caps.append((i, cap))
            print(f'  摄像头 {i} - OK')
    
    if len(caps) == 0:
        print('没有摄像头！')
        return
    
    detector = SimpleObjectDetector()
    current_color = 'red'
    
    print('\n控制说明：')
    print('  R - 红色')
    print('  G - 绿色')
    print('  B - 蓝色')
    print('  Y - 黄色')
    print('  ESC - 退出')
    print('  1 - 只显示摄像头 0')
    print('  2 - 只显示摄像头 1')
    print('  3 - 只显示摄像头 2')
    print('  0 - 显示所有摄像头')
    print()
    
    display_mode = 0
    show_mask = False
    
    while True:
        frames = []
        masks = []
        
        for idx, cap in caps:
            ret, frame = cap.read()
            if ret:
                objects, result, mask = detector.detect(frame, current_color)
                
                label = f'Cam {idx}'
                if idx == 0:
                    label = 'LEFT (0)'
                elif idx == 1:
                    label = 'CENTER (1)'
                elif idx == 2:
                    label = 'RIGHT (2)'
                
                cv2.putText(result, label, (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
                
                frames.append((idx, result, mask))
        
        if display_mode == 0:
            if len(frames) >= 3:
                row1 = cv2.hconcat([f[1] for f in frames[:2]])
                h, w = frames[0][1].shape[:2]
                pad = (row1.shape[1] - w) // 2
                frame3 = cv2.copyMakeBorder(frames[2][1], 0, 0, pad, pad, 
                                            cv2.BORDER_CONSTANT, value=(0, 0, 0))
                combined = cv2.vconcat([row1, frame3])
            else:
                combined = frames[0][1]
        else:
            target_frame = None
            for idx, frame, mask in frames:
                if idx == display_mode - 1:
                    target_frame = frame
                    break
            if target_frame is not None:
                combined = target_frame
            else:
                combined = np.zeros((480, 640, 3), dtype=np.uint8)
        
        cv2.putText(combined, f'Color: {current_color.upper()}', 
                   (10, combined.shape[0] - 10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        cv2.imshow('Detection', combined)
        
        key = cv2.waitKey(1) & 0xFF
        if key == 27:
            break
        elif key == ord('r') or key == ord('R'):
            current_color = 'red'
        elif key == ord('g') or key == ord('G'):
            current_color = 'green'
        elif key == ord('b') or key == ord('B'):
            current_color = 'blue'
        elif key == ord('y') or key == ord('Y'):
            current_color = 'yellow'
        elif key == ord('0'):
            display_mode = 0
            print('显示所有摄像头')
        elif key == ord('1'):
            display_mode = 1
            print('只显示摄像头 0 (LEFT)')
        elif key == ord('2'):
            display_mode = 2
            print('只显示摄像头 1 (CENTER)')
        elif key == ord('3'):
            display_mode = 3
            print('只显示摄像头 2 (RIGHT)')
    
    for idx, cap in caps:
        cap.release()
    cv2.destroyAllWindows()
    print('完成！')

if __name__ == '__main__':
    main()

