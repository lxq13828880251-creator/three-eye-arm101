
import cv2
import numpy as np
import json
import os

class AutoCalibration:
    def __init__(self):
        self.calibration_file = 'calibration_data.json'
        self.calibration_points = []
        self.chessboard_size = (9, 6)
        self.object_points = []
        self.image_points = []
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
    print('  Auto Calibration Tool')
    print('=' * 60)
    
    calib = AutoCalibration()
    
    print('\nStarting camera 1...')
    cap = cv2.VideoCapture(1)
    
    if not cap.isOpened():
        print('Cannot open camera 1!')
        return
    
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    cv2.namedWindow('Calibration')
    
    print('\nInstructions:')
    print('  1. Show chessboard to camera')
    print('  2. When detected, corners will show')
    print('  3. Press SPACE to add manual point')
    print('  4. Press S to save')
    print('  5. Press C to clear')
    print('  6. Press ESC to exit')
    print('\nReady! Show chessboard...')
    
    pending_click = None
    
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
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        display = frame.copy()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        ret_chess, corners = cv2.findChessboardCorners(
            gray, calib.chessboard_size, 
            cv2.CALIB_CB_ADAPTIVE_THRESH + cv2.CALIB_CB_NORMALIZE_IMAGE
        )
        
        if ret_chess:
            cv2.drawChessboardCorners(display, calib.chessboard_size, corners, ret_chess)
            cx = int(corners[0][0][0])
            cy = int(corners[0][0][1])
            cv2.putText(display, 'CHESSBOARD DETECTED!', 
                       (cx, cy - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        for i, p in enumerate(calib.calibration_points):
            cx, cy = p['camera']
            rx, ry = p['robot']
            cv2.circle(display, (cx, cy), 10, (0, 255, 0), -1)
            label = '#%d: j1=%d j2+j3=%d' % (i+1, rx, ry)
            cv2.putText(display, label, (cx+15, cy), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        cv2.putText(display, 'Points: %d/4' % len(calib.calibration_points), 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
        
        if ret_chess:
            cv2.putText(display, 'Chessboard: YES', (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        else:
            cv2.putText(display, 'Chessboard: NO', (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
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
        elif key == 32:
            print('\nSPACE pressed - manual mode: click image, then enter coords')
    
    cap.release()
    cv2.destroyAllWindows()
    print('\nDone')

if __name__ == '__main__':
    main()

