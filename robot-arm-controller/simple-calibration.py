
import cv2
import numpy as np
import json
import os

class SimpleCalibration:
    def __init__(self):
        self.calibration_file = 'calibration_data.json'
        self.calibration_points = []
        self.load_calibration()
    
    def load_calibration(self):
        if os.path.exists(self.calibration_file):
            try:
                with open(self.calibration_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.calibration_points = data.get('points', [])
                    print('Loaded', len(self.calibration_points), 'points')
            except:
                pass
    
    def save_calibration(self):
        data = {'points': self.calibration_points}
        try:
            with open(self.calibration_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print('Saved', len(self.calibration_points), 'points')
            return True
        except:
            return False

def main():
    print('=' * 60)
    print('  Simple Calibration Tool')
    print('=' * 60)
    
    calib = SimpleCalibration()
    
    print('\nStarting camera 1...')
    cap = cv2.VideoCapture(1)
    
    if not cap.isOpened():
        print('Cannot open camera 1!')
        return
    
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    cv2.namedWindow('Calibration')
    
    print('\nInstructions:')
    print('  1. Move robot to a position with gamepad')
    print('  2. Click on the image at that position')
    print('  3. Enter j1 angle in console')
    print('  4. Enter j2+j3 angle in console')
    print('  5. Repeat 4-6 times (cover the workspace)')
    print('  6. Press S to save')
    print('  7. Press C to clear all')
    print('  8. Press ESC to exit')
    print('\nReady!')
    
    pending_click = None
    
    def mouse_callback(event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            print('\n---')
            print('Clicked at image position:', (x, y))
            print('Please enter robot coordinates:')
            try:
                j1 = int(input('  j1 (base rotation): '))
                j2j3 = int(input('  j2+j3 (arm height): '))
                
                calib.calibration_points.append({
                    'camera': (x, y),
                    'robot': (j1, j2j3)
                })
                print('Added point', len(calib.calibration_points))
            except ValueError:
                print('Invalid number, please click again')
    
    cv2.setMouseCallback('Calibration', mouse_callback)
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        display = frame.copy()
        
        for i, point in enumerate(calib.calibration_points):
            cx, cy = point['camera']
            rx, ry = point['robot']
            
            cv2.circle(display, (cx, cy), 12, (0, 255, 0), -1)
            cv2.circle(display, (cx, cy), 8, (0, 0, 255), -1)
            
            label = '#%d: j1=%d, j2+j3=%d' % (i+1, rx, ry)
            cv2.putText(display, label, (cx + 20, cy), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        status = 'Points: %d/4' % len(calib.calibration_points)
        cv2.putText(display, status, (10, 35), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 0), 3)
        
        if len(calib.calibration_points) >= 4:
            cv2.putText(display, 'READY TO SAVE!', (10, 70), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        
        cv2.imshow('Calibration', display)
        
        key = cv2.waitKey(1) & 0xFF
        if key == 27:
            break
        elif key == ord('s') or key == ord('S'):
            if len(calib.calibration_points) >= 4:
                calib.save_calibration()
                print('Calibration saved!')
            else:
                print('Need at least 4 points!')
        elif key == ord('c') or key == ord('C'):
            calib.calibration_points = []
            print('All points cleared')
    
    cap.release()
    cv2.destroyAllWindows()
    print('\nDone!')

if __name__ == '__main__':
    main()

