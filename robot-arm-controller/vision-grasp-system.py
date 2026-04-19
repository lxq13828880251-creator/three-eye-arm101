
import cv2
import numpy as np
import json
import os
import time
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import threading
import sys

sys.path.insert(0, os.path.dirname(__file__))
from robot_arm import RobotArm

class VisionGraspSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Vision Grasp System")
        self.root.geometry("1500x900")
        
        self.calibration_file = 'calibration_data.json'
        self.calibration_points = []
        self.load_calibration()
        
        self.arm = RobotArm()
        self.arm_connected = False
        
        self.caps = []
        self.init_cameras()
        
        self.color_ranges = {
            'red': [(0, 120, 70), (10, 255, 255)],
            'red2': [(170, 120, 70), (180, 255, 255)],
            'green': [(35, 50, 50), (85, 255, 255)],
            'blue': [(90, 50, 50), (130, 255, 255)],
            'yellow': [(20, 100, 100), (40, 255, 255)],
        }
        
        self.current_color = 'red'
        self.detected_objects = []
        
        self.pending_calibration_click = None
        self.is_running = True
        self.is_grasping = False
        
        self.last_combined = None
        self.display_image = None
        self.original_combined_size = None
        self.display_scale = 1.0
        self.display_offset = (0, 0)
        
        self.setup_ui()
        self.update_thread = threading.Thread(target=self.update_loop, daemon=True)
        self.update_thread.start()
    
    def init_cameras(self):
        print('Init cameras...')
        for i in [0, 1, 2]:
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                self.caps.append((i, cap))
                print('  Camera', i, '- OK')
        print('Total:', len(self.caps), 'cameras')
    
    def load_calibration(self):
        if os.path.exists(self.calibration_file):
            try:
                with open(self.calibration_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.calibration_points = data.get('points', [])
                    print('Loaded', len(self.calibration_points), 'points')
            except Exception as e:
                print('Load failed:', e)
    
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
    
    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)
        
        left_frame = ttk.LabelFrame(main_frame, text="Control Panel", padding="10")
        left_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        
        ttk.Label(left_frame, text="Arm Connection:", font=('Arial', 10, 'bold')).pack(anchor=tk.W, pady=5)
        self.arm_status_label = ttk.Label(left_frame, text="Status: Disconnected", foreground='red')
        self.arm_status_label.pack(anchor=tk.W)
        
        ttk.Button(left_frame, text="Connect Arm", 
                  command=self.connect_arm).pack(fill=tk.X, pady=5)
        
        ttk.Button(left_frame, text="Home Position", 
                  command=self.arm_home).pack(fill=tk.X, pady=5)
        
        ttk.Separator(left_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        ttk.Label(left_frame, text="Color Detection:").pack(anchor=tk.W, pady=5)
        self.color_var = tk.StringVar(value='red')
        color_frame = ttk.Frame(left_frame)
        color_frame.pack(fill=tk.X, pady=5)
        colors = [('Red', 'red'), ('Green', 'green'), ('Blue', 'blue'), ('Yellow', 'yellow')]
        for text, val in colors:
            rb = ttk.Radiobutton(color_frame, text=text, variable=self.color_var, 
                                 value=val, command=self.on_color_change)
            rb.pack(anchor=tk.W)
        
        ttk.Separator(left_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        ttk.Label(left_frame, text="Calibration:", font=('Arial', 10, 'bold')).pack(anchor=tk.W, pady=5)
        self.calib_status_label = ttk.Label(left_frame, text="Points: " + str(len(self.calibration_points)))
        self.calib_status_label.pack(anchor=tk.W)
        
        ttk.Button(left_frame, text="Add Calibration Point", 
                  command=self.start_calibration).pack(fill=tk.X, pady=5)
        
        ttk.Button(left_frame, text="Save Calibration", 
                  command=self.save_calibration_and_update).pack(fill=tk.X, pady=5)
        
        ttk.Button(left_frame, text="Clear Calibration", 
                  command=self.clear_calibration).pack(fill=tk.X, pady=5)
        
        ttk.Separator(left_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        ttk.Label(left_frame, text="Grasp Control:", font=('Arial', 10, 'bold')).pack(anchor=tk.W, pady=5)
        ttk.Button(left_frame, text="Click to Grasp", 
                  command=self.start_grasp_mode).pack(fill=tk.X, pady=5)
        
        ttk.Separator(left_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        self.log_text = tk.Text(left_frame, height=10, width=30)
        self.log_text.pack(fill=tk.BOTH, expand=True, pady=5)
        
        right_frame = ttk.LabelFrame(main_frame, text="Three Cameras", padding="10")
        right_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(0, weight=1)
        
        self.canvas = tk.Canvas(right_frame, bg='black')
        self.canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        
        self.status_label = ttk.Label(right_frame, text="Ready", font=('Arial', 12))
        self.status_label.grid(row=1, column=0, pady=5)
        
        self.mode = 'normal'
    
    def log(self, message):
        self.log_text.insert(tk.END, message + '\n')
        self.log_text.see(tk.END)
        print(message)
    
    def connect_arm(self):
        if self.arm.connect():
            self.arm_connected = True
            self.arm_status_label.config(text="Status: Connected", foreground='green')
            self.log('Arm connected')
        else:
            self.log('Arm connect failed')
    
    def arm_home(self):
        if not self.arm_connected:
            self.log('Connect arm first')
            return
        self.arm.home_position()
        self.log('Arm home')
    
    def on_color_change(self):
        self.current_color = self.color_var.get()
        self.log('Color: ' + self.current_color)
    
    def start_calibration(self):
        self.mode = 'calibration'
        self.status_label.config(text="Calibration: Click image")
        self.log('Calibration mode')
    
    def start_grasp_mode(self):
        if len(self.calibration_points) < 4:
            self.log('Need at least 4 points')
            return
        if not self.arm_connected:
            self.log('Connect arm first')
            return
        self.mode = 'grasp'
        self.status_label.config(text="Grasp: Click object")
        self.log('Grasp mode')
    
    def clear_calibration(self):
        self.calibration_points = []
        self.calib_status_label.config(text="Points: " + str(len(self.calibration_points)))
        self.log('Cleared')
    
    def save_calibration_and_update(self):
        if self.save_calibration():
            self.calib_status_label.config(text="Points: " + str(len(self.calibration_points)))
            self.log('Saved')
    
    def on_canvas_click(self, event):
        self.log('Canvas click at: (' + str(event.x) + ', ' + str(event.y) + ')')
        
        if self.mode == 'calibration':
            camera1_pos = self.canvas_to_camera1(event.x, event.y)
            if camera1_pos is None:
                self.log('Click outside camera 1 area!')
                return
            self.pending_calibration_click = camera1_pos
            self.log('Calibration point (camera 1): (' + str(camera1_pos[0]) + ', ' + str(camera1_pos[1]) + ')')
            self.root.after(100, self.get_calibration_input)
        elif self.mode == 'grasp':
            self.handle_grasp_click(event.x, event.y)
    
    def get_calibration_input(self):
        dialog = tk.Toplevel(self.root)
        dialog.title('Enter Robot Coords')
        dialog.geometry('300x200')
        
        ttk.Label(dialog, text='Click: ' + str(self.pending_calibration_click)).pack(pady=10)
        
        ttk.Label(dialog, text='j1 (base) angle:').pack()
        j1_entry = ttk.Entry(dialog)
        j1_entry.pack(pady=5)
        
        ttk.Label(dialog, text='j2+j3 (arm) angle:').pack()
        j2j3_entry = ttk.Entry(dialog)
        j2j3_entry.pack(pady=5)
        
        def on_ok():
            try:
                j1 = int(j1_entry.get())
                j2j3 = int(j2j3_entry.get())
                self.calibration_points.append({
                    'camera': self.pending_calibration_click,
                    'robot': (j1, j2j3)
                })
                self.calib_status_label.config(text="Points: " + str(len(self.calibration_points)))
                self.log('Added: camera' + str(self.pending_calibration_click) + ' -> robot(' + str(j1) + ', ' + str(j2j3) + ')')
                dialog.destroy()
            except ValueError:
                self.log('Invalid input')
        
        ttk.Button(dialog, text='OK', command=on_ok).pack(pady=10)
    
    def canvas_to_camera1(self, canvas_x, canvas_y):
        if self.original_combined_size is None:
            return None
        
        offset_x, offset_y = self.display_offset
        orig_x = (canvas_x - offset_x) / self.display_scale
        orig_y = (canvas_y - offset_y) / self.display_scale
        
        orig_w, orig_h = self.original_combined_size
        if orig_x < 0 or orig_x >= orig_w or orig_y < 0 or orig_y >= orig_h:
            return None
        
        camera1_x = orig_x - 640
        camera1_y = orig_y
        
        if camera1_x < 0 or camera1_x >= 640 or camera1_y < 0 or camera1_y >= 480:
            return None
        
        return (int(camera1_x), int(camera1_y))
    
    def handle_grasp_click(self, x, y):
        if self.is_grasping:
            self.log('Grasping in progress...')
            return
        
        self.log('Click at canvas: (' + str(x) + ', ' + str(y) + ')')
        
        camera1_pos = self.canvas_to_camera1(x, y)
        if camera1_pos is None:
            self.log('Click outside camera 1 area!')
            return
        
        cx, cy = camera1_pos
        self.log('Click in camera 1: (' + str(cx) + ', ' + str(cy) + ')')
        self.log('Detected objects: ' + str(len(self.detected_objects)))
        
        for i, obj in enumerate(self.detected_objects):
            ox, oy = obj['center']
            self.log('  Obj ' + str(i) + ': (' + str(ox) + ', ' + str(oy) + ')')
            dist = ((cx - ox)**2 + (cy - oy)**2)**0.5
            self.log('    Dist: ' + str(int(dist)))
            if dist < 200:
                self.log('Selected object ' + str(i) + '!')
                robot_pos = self.camera_to_robot(ox, oy)
                if robot_pos:
                    self.log('Robot target: j1=' + str(robot_pos[0]) + ', j2+j3=' + str(robot_pos[1]))
                    threading.Thread(target=self.execute_grasp, args=(robot_pos,), daemon=True).start()
                break
    
    def camera_to_robot(self, cx, cy):
        if len(self.calibration_points) < 4:
            return None
        
        src = np.array([p['camera'] for p in self.calibration_points], dtype=np.float32)
        dst = np.array([p['robot'] for p in self.calibration_points], dtype=np.float32)
        
        H, _ = cv2.findHomography(src, dst)
        
        point = np.array([[cx, cy]], dtype=np.float32).reshape(-1, 1, 2)
        robot_point = cv2.perspectiveTransform(point, H)
        
        return (int(robot_point[0][0][0]), int(robot_point[0][0][1]))
    
    def execute_grasp(self, robot_pos):
        self.is_grasping = True
        self.status_label.config(text="Grasping...")
        self.log('Start grasp...')
        
        try:
            j1_target, j2j3_target = robot_pos
            
            self.log('  [1/5] Open gripper...')
            self.arm.set_servo_angle('j6', 160)
            time.sleep(0.5)
            
            self.log('  [2/5] Move to approach...')
            self.arm.set_servo_angle('j1', j1_target)
            self.arm.set_servo_angle('j2', 150)
            self.arm.set_servo_angle('j3', 150)
            time.sleep(1.5)
            
            self.log('  [3/5] Descend...')
            j2_part = j2j3_target - 100
            j3_part = 100
            self.arm.set_servo_angle('j2', j2_part)
            self.arm.set_servo_angle('j3', j3_part)
            time.sleep(1.0)
            
            self.log('  [4/5] Close gripper...')
            self.arm.set_servo_angle('j6', 220)
            time.sleep(0.8)
            
            self.log('  [5/5] Lift...')
            self.arm.set_servo_angle('j2', 120)
            self.arm.set_servo_angle('j3', 120)
            time.sleep(1.5)
            
            self.log('Grasp complete!')
            self.status_label.config(text="Grasp complete!")
            
        except Exception as e:
            self.log('Grasp failed: ' + str(e))
            self.status_label.config(text="Grasp failed")
        
        self.is_grasping = False
        self.mode = 'normal'
    
    def detect_objects(self, frame):
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        mask = None
        if self.current_color == 'red':
            lower1, upper1 = self.color_ranges['red']
            lower2, upper2 = self.color_ranges['red2']
            mask1 = cv2.inRange(hsv, np.array(lower1), np.array(upper1))
            mask2 = cv2.inRange(hsv, np.array(lower2), np.array(upper2))
            mask = cv2.bitwise_or(mask1, mask2)
        else:
            lower, upper = self.color_ranges[self.current_color]
            mask = cv2.inRange(hsv, np.array(lower), np.array(upper))
        
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        objects = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 500:
                x, y, w, h = cv2.boundingRect(contour)
                cx = x + w // 2
                cy = y + h // 2
                objects.append({
                    'center': (cx, cy),
                    'bbox': (x, y, w, h),
                    'area': area
                })
        
        return objects, mask
    
    def update_loop(self):
        while self.is_running:
            frames = []
            for idx, cap in self.caps:
                ret, frame = cap.read()
                if ret:
                    frames.append((idx, frame))
            
            if len(frames) >= 3:
                display_frames = []
                self.detected_objects = []
                
                for idx, frame in frames:
                    if idx == 1:
                        objects, mask = self.detect_objects(frame)
                        self.detected_objects = objects
                        
                        for obj in objects:
                            x, y, w, h = obj['bbox']
                            cx, cy = obj['center']
                            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                            cv2.circle(frame, (cx, cy), 5, (0, 0, 255), -1)
                            cv2.putText(frame, '(' + str(cx) + ',' + str(cy) + ')', 
                                       (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
                    
                    label = 'Cam ' + str(idx)
                    if idx == 0:
                        label = 'LEFT (0)'
                    elif idx == 1:
                        label = 'CENTER (1)'
                    elif idx == 2:
                        label = 'RIGHT (2)'
                    
                    cv2.putText(frame, label, (10, 30), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
                    display_frames.append(frame)
                
                if len(display_frames) >= 3:
                    row1 = cv2.hconcat(display_frames[:2])
                    h, w = display_frames[0].shape[:2]
                    pad = (row1.shape[1] - w) // 2
                    frame3 = cv2.copyMakeBorder(display_frames[2], 0, 0, pad, pad, 
                                               cv2.BORDER_CONSTANT, value=(0, 0, 0))
                    combined = cv2.vconcat([row1, frame3])
                    self.last_combined = combined
                    self.original_combined_size = (combined.shape[1], combined.shape[0])
                    
                    rgb = cv2.cvtColor(combined, cv2.COLOR_BGR2RGB)
                    img = Image.fromarray(rgb)
                    
                    canvas_w = self.canvas.winfo_width()
                    canvas_h = self.canvas.winfo_height()
                    if canvas_w > 10 and canvas_h > 10:
                        orig_w, orig_h = self.original_combined_size
                        scale_w = canvas_w / orig_w
                        scale_h = canvas_h / orig_h
                        self.display_scale = min(scale_w, scale_h)
                        new_w = int(orig_w * self.display_scale)
                        new_h = int(orig_h * self.display_scale)
                        self.display_offset = ((canvas_w - new_w) // 2, (canvas_h - new_h) // 2)
                        img.thumbnail((canvas_w, canvas_h), Image.Resampling.LANCZOS)
                    else:
                        self.display_scale = 1.0
                        self.display_offset = (0, 0)
                    
                    self.display_image = ImageTk.PhotoImage(image=img)
                    self.canvas.create_image(0, 0, anchor=tk.NW, image=self.display_image)
            
            time.sleep(0.03)

def main():
    root = tk.Tk()
    app = VisionGraspSystem(root)
    
    def on_closing():
        app.is_running = False
        for idx, cap in app.caps:
            cap.release()
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()

if __name__ == '__main__':
    main()

