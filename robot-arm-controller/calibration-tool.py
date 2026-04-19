
import cv2
import numpy as np
import json
import os

class CalibrationTool:
    def __init__(self):
        self.calibration_file = 'calibration_data.json'
        self.calibration_points = []
        self.current_frame = None
        self.click_point = None
        self.robot_positions = []
        
    def load_calibration(self):
        if os.path.exists(self.calibration_file):
            try:
                with open(self.calibration_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.calibration_points = data.get('points', [])
                    print('Loaded', len(self.calibration_points), 'points')
                    return True
            except Exception as e:
                print('Load failed:', e)
        return False
    
    def save_calibration(self):
        data = {'points': self.calibration_points}
        try:
            with open(self.calibration_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print('Saved', len(self.calibration_points), 'points')
            return True
        except Exception as e:
            print('Save failed:', e)
            return False
    
    def add_calibration_point(self, camera_x, camera_y, robot_x, robot_y, robot_z=None):
        point = {
            'camera': (camera_x, camera_y),
            'robot': (robot_x, robot_y)
        }
        if robot_z is not None:
            point['robot_z'] = robot_z
        self.calibration_points.append(point)
        print('Added point: camera', (camera_x, camera_y), '-> robot', (robot_x, robot_y))
    
    def calculate_homography(self):
        if len(self.calibration_points) < 4:
            print('Need at least 4 points')
            return None
        
        src_points = []
        dst_points = []
        
        for point in self.calibration_points:
            src_points.append(point['camera'])
            dst_points.append(point['robot'])
        
        src_points = np.array(src_points, dtype=np.float32)
        dst_points = np.array(dst_points, dtype=np.float32)
        
        H, _ = cv2.findHomography(src_points, dst_points)
        print('Homography calculated')
        return H

def mouse_callback(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        param['click_point'] = (x, y)
        print('Clicked at:', (x, y))

def run_calibration():
    print('=' * 60)
    print('  Calibration Tool')
    print('=' * 60)
    
    calib = CalibrationTool()
    calib.load_calibration()
    
    print('\nStarting camera 1...')
    cap = cv2.VideoCapture(1)
    
    if not cap.isOpened():
        print('Cannot open camera 1!')
        return
    
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    cv2.namedWindow('Calibration')
    param = {'click_point': None}
    cv2.setMouseCallback('Calibration', mouse_callback, param)
    
    print('\nInstructions:')
    print('  1. Click on the image')
    print('  2. Enter robot coordinates')
    print('  3. Repeat at least 4 times')
    print('  4. Press S to save')
    print('  5. Press C to clear all')
    print('  6. Press ESC to exit')
    print('\nStart...')
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        display_frame = frame.copy()
        
        for i, point in enumerate(calib.calibration_points):
            x, y = point['camera']
            rx, ry = point['robot']
            cv2.circle(display_frame, (x, y), 8, (0, 255, 0), -1)
            label = '#%d:(%d,%d)' % (i+1, rx, ry)
            cv2.putText(display_frame, label, 
                       (x + 10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        if param['click_point']:
            x, y = param['click_point']
            cv2.circle(display_frame, (x, y), 10, (0, 0, 255), 2)
            
            print('\nClicked at', (x, y))
            print('Enter robot coordinates:')
            
            try:
                robot_x = int(input('  Robot X (j1 angle): '))
                robot_y = int(input('  Robot Y (j2+j3 angle): '))
                
                calib.add_calibration_point(x, y, robot_x, robot_y)
                print('Added point', len(calib.calibration_points))
                
            except ValueError:
                print('Invalid input, click again')
            
            param['click_point'] = None
        
        label = 'Points: %d/4+' % len(calib.calibration_points)
        cv2.putText(display_frame, label, 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
        
        cv2.imshow('Calibration', display_frame)
        
        key = cv2.waitKey(1) & 0xFF
        if key == 27:
            break
        elif key == ord('s') or key == ord('S'):
            if len(calib.calibration_points) >= 4:
                calib.save_calibration()
                H = calib.calculate_homography()
                if H is not None:
                    print('Calibration complete!')
            else:
                print('Need at least 4 points to save')
        elif key == ord('c') or key == ord('C'):
            calib.calibration_points = []
            print('Cleared all points')
    
    cap.release()
    cv2.destroyAllWindows()
    print('\nDone')

if __name__ == '__main__':
    run_calibration()

