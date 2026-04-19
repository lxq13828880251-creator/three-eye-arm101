
import cv2
import numpy as np
import json
import os

class EasyCalibration:
    def __init__(self):
        self.calibration_file = 'calibration_data.json'
        self.calibration_points = []
        self.preset_robot_positions = []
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
    print('  Easy Calibration Tool')
    print('=' * 60)
    
    calib = EasyCalibration()
    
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
    print('  2. Click on the image at the robot position')
    print('  3. Enter j1 and j2+j3 angles in console')
    print('  4. Repeat 4-6 times')
    print('  5. Press S to save')
    print('  6. Press C to clear')
    print('  7. Press ESC to exit')
    print('\nReady!')
    
    pending_click = None
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        display = frame.copy()
        
        for i, p in enumerate(calib.calibration_points):
            cx, cy = p['camera']
            rx, ry = p['robot']
            cv2.circle(display, (cx, cy), 10, (0, 255, 0), -1)
            label = '#%d: j1=%d j2+j3=%d' % (i+1, rx, ry)
            cv2.putText(display, label, (cx+15, cy), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        cv2.putText(display, 'Points: %d/4' % len(calib.calibration_points), 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
        
        cv2.imshow('Calibration', display)
        
        key = cv2.waitKey(1) & 0xFF
        if key == 27:
            break
        elif key == ord('s') or key == ord('S'):
            if len(calib.calibration_points) >= 4:
                calib.save_calibration()
                print('Saved!')
            else:
                print('Need at least 4 points')
        elif key == ord('c') or key == ord('C'):
            calib.calibration_points = []
            print('Cleared all')
        
        mouse_x, mouse_y = -1, -1
        def mouse_cb(event, x, y, flags, param):
            if event == cv2.EVENT_LBUTTONDOWN:
                print('\nClicked at', (x, y))
                print('Enter robot coordinates:')
                try:
                    j1 = int(input('  j1 angle: '))
                    j2j3 = int(input('  j2+j3 angle: '))
                    calib.calibration_points.append({
                        'camera': (x, y),
                        'robot': (j1, j2j3)
                    })
                    print('Added point', len(calib.calibration_points))
                except ValueError:
                    print('Invalid input, try again')
        
        cv2.setMouseCallback('Calibration', mouse_cb)
    
    cap.release()
    cv2.destroyAllWindows()
    print('\nDone')

if __name__ == '__main__':
    main()

