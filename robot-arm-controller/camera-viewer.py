
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time

try:
    import cv2
    from PIL import Image, ImageTk
    OPENCV_AVAILABLE = True
except ImportError:
    OPENCV_AVAILABLE = False
    print('需要安装 opencv-python 和 Pillow')

class CameraViewer:
    def __init__(self, root):
        self.root = root
        self.root.title('三目摄像头查看器')
        self.root.geometry('1200x800')
        
        self.caps = {}
        self.running = False
        self.update_thread = None
        
        self.create_ui()
    
    def create_ui(self):
        main_frame = ttk.Frame(self.root, padding='10')
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        control_frame = ttk.LabelFrame(main_frame, text='摄像头控制', padding='10')
        control_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(control_frame, text='检测摄像头', command=self.detect_cameras).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text='启动全部摄像头', command=self.start_all_cameras).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text='停止全部摄像头', command=self.stop_all_cameras).pack(side=tk.LEFT, padx=5)
        
        self.camera_status_var = tk.StringVar(value='摄像头状态: 未检测')
        ttk.Label(control_frame, textvariable=self.camera_status_var).pack(side=tk.LEFT, padx=20)
        
        ttk.Separator(main_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        camera_frame = ttk.Frame(main_frame)
        camera_frame.pack(fill=tk.BOTH, expand=True)
        
        self.camera_labels = {}
        for i in range(3):
            frame = ttk.LabelFrame(camera_frame, text=f'摄像头 {i}', padding='5')
            frame.grid(row=0, column=i, sticky='nsew', padx=5, pady=5)
            
            label = tk.Label(frame, text=f'摄像头 {i}\n未启动', bg='gray', fg='white', width=30, height=15)
            label.pack(fill=tk.BOTH, expand=True)
            
            self.camera_labels[i] = label
        
        for i in range(3):
            camera_frame.columnconfigure(i, weight=1)
        
        camera_frame.rowconfigure(0, weight=1)
    
    def detect_cameras(self):
        if not OPENCV_AVAILABLE:
            messagebox.showerror('错误', '请先安装 opencv-python 和 Pillow')
            return
        
        cameras = []
        for i in range(10):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                cameras.append(i)
                cap.release()
        
        self.camera_status_var.set(f'检测到 {len(cameras)} 个摄像头: {cameras}')
        messagebox.showinfo('检测结果', f'检测到 {len(cameras)} 个摄像头:\n{cameras}')
    
    def start_all_cameras(self):
        if not OPENCV_AVAILABLE:
            messagebox.showerror('错误', '请先安装 opencv-python 和 Pillow')
            return
        
        if self.running:
            messagebox.showwarning('警告', '摄像头已在运行')
            return
        
        for i in range(3):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
                self.caps[i] = cap
                self.camera_labels[i].config(text=f'摄像头 {i}\n已启动', bg='green')
                print(f'摄像头 {i} 已启动')
            else:
                self.camera_labels[i].config(text=f'摄像头 {i}\n无法打开', bg='red')
                print(f'摄像头 {i} 无法打开')
        
        if len(self.caps) > 0:
            self.running = True
            self.update_thread = threading.Thread(target=self.update_cameras, daemon=True)
            self.update_thread.start()
            self.camera_status_var.set(f'正在运行 {len(self.caps)} 个摄像头')
    
    def stop_all_cameras(self):
        self.running = False
        
        for i in list(self.caps.keys()):
            if i in self.caps:
                self.caps[i].release()
                del self.caps[i]
                self.camera_labels[i].config(text=f'摄像头 {i}\n已停止', bg='gray')
                print(f'摄像头 {i} 已停止')
        
        self.camera_status_var.set('摄像头状态: 已停止')
    
    def update_cameras(self):
        while self.running:
            for i in list(self.caps.keys()):
                if i in self.caps and self.caps[i].isOpened():
                    ret, frame = self.caps[i].read()
                    if ret:
                        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        img = Image.fromarray(frame)
                        imgtk = ImageTk.PhotoImage(image=img)
                        self.camera_labels[i].config(image=imgtk, text='')
                        self.camera_labels[i].image = imgtk
            
            time.sleep(0.03)
    
    def on_closing(self):
        self.stop_all_cameras()
        self.root.destroy()

if __name__ == '__main__':
    if not OPENCV_AVAILABLE:
        print('正在安装依赖库...')
        import subprocess
        import sys
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'opencv-python', 'Pillow'])
            print('依赖库安装完成，请重新运行程序')
        except:
            print('请手动安装: pip install opencv-python Pillow')
        sys.exit(1)
    
    root = tk.Tk()
    app = CameraViewer(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()
