
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import json
import time

from config import Config
from robot_arm import RobotArm
from doubao_api import DoubaoAPI

try:
    from vision import VisionSystem
    VISION_AVAILABLE = True
except Exception as e:
    VISION_AVAILABLE = False
    print(f'视觉模块加载失败: {e}')

try:
    from speech import SpeechSystem
    SPEECH_AVAILABLE = True
except Exception as e:
    SPEECH_AVAILABLE = False
    print(f'语音模块加载失败: {e}')

class RobotArmController:
    def __init__(self, root):
        self.root = root
        self.root.title('三目机械手控制系统')
        self.root.geometry('900x700')
        
        self.robot = RobotArm()
        self.api = DoubaoAPI()
        
        self.vision = None
        if VISION_AVAILABLE:
            self.vision = VisionSystem()
        
        self.speech = None
        if SPEECH_AVAILABLE:
            self.speech = SpeechSystem()
        
        self.auto_executing = False
        self.current_context = ''
        
        self.create_ui()
    
    def create_ui(self):
        self.main_frame = ttk.Frame(self.root, padding='10')
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        self.left_frame = ttk.Frame(self.main_frame)
        self.left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        self.right_frame = ttk.Frame(self.main_frame)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        self.create_connection_panel()
        self.create_control_panel()
        self.create_log_panel()
    
    def create_connection_panel(self):
        conn_frame = ttk.LabelFrame(self.left_frame, text='连接设置', padding='10')
        conn_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(conn_frame, text='串口:').grid(row=0, column=0, sticky=tk.W, pady=5)
        self.port_var = tk.StringVar(value=Config.SERIAL_PORT)
        ttk.Entry(conn_frame, textvariable=self.port_var, width=15).grid(row=0, column=1, sticky=tk.W, pady=5)
        
        self.connect_btn = ttk.Button(conn_frame, text='连接机械手', command=self.connect_robot)
        self.connect_btn.grid(row=0, column=2, padx=5, pady=5)
        
        self.disconnect_btn = ttk.Button(conn_frame, text='断开连接', command=self.disconnect_robot, state=tk.DISABLED)
        self.disconnect_btn.grid(row=0, column=3, padx=5, pady=5)
        
        ttk.Label(conn_frame, text='状态:').grid(row=1, column=0, sticky=tk.W, pady=5)
        self.status_var = tk.StringVar(value='未连接')
        self.status_label = tk.Label(conn_frame, textvariable=self.status_var, font=('Arial', 10, 'bold'), fg='red')
        self.status_label.grid(row=1, column=1, columnspan=3, sticky=tk.W, pady=5)
        
        ttk.Separator(self.left_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
    
    def create_control_panel(self):
        control_frame = ttk.LabelFrame(self.left_frame, text='机械手控制', padding='10')
        control_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        servo_frame = ttk.Frame(control_frame)
        servo_frame.pack(fill=tk.X, pady=5)
        
        self.servo_vars = {}
        row = 0
        for servo_name in Config.ROBOT_ARM_SERVOS:
            ttk.Label(servo_frame, text=f'{servo_name}:').grid(row=row, column=0, sticky=tk.W, pady=2)
            var = tk.DoubleVar(value=180)
            scale = ttk.Scale(servo_frame, from_=0, to=360, variable=var, length=150)
            scale.grid(row=row, column=1, padx=5, pady=2)
            label = ttk.Label(servo_frame, text='180°', width=8)
            label.grid(row=row, column=2, pady=2)
            
            var.trace_add('write', lambda *args, n=servo_name, v=var, l=label: self.on_servo_change(n, v, l))
            
            self.servo_vars[servo_name] = {'var': var, 'label': label}
            row += 1
        
        ttk.Separator(control_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        action_frame = ttk.Frame(control_frame)
        action_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(action_frame, text='回原点', command=self.home_position).pack(side=tk.LEFT, padx=2)
        ttk.Button(action_frame, text='抓取', command=self.grasp).pack(side=tk.LEFT, padx=2)
        ttk.Button(action_frame, text='释放', command=self.release).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(control_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        ai_frame = ttk.LabelFrame(control_frame, text='AI 功能', padding='10')
        ai_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(ai_frame, text='分析场景', command=self.analyze_scene).pack(side=tk.LEFT, padx=2)
        ttk.Button(ai_frame, text='语音指令', command=self.voice_command).pack(side=tk.LEFT, padx=2)
        self.auto_btn = ttk.Button(ai_frame, text='自动执行', command=self.toggle_auto)
        self.auto_btn.pack(side=tk.LEFT, padx=2)
    
    def create_log_panel(self):
        log_frame = ttk.LabelFrame(self.right_frame, text='系统日志', padding='10')
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=20, wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        self.log('三目机械手控制系统已启动')
        self.log(f'配置 - 串口: {Config.SERIAL_PORT}, 波特率: {Config.SERIAL_BAUDRATE}')
        self.log(f'舵机配置: {Config.ROBOT_ARM_SERVOS}')
    
    def log(self, message):
        timestamp = time.strftime('%H:%M:%S')
        self.log_text.insert(tk.END, f'[{timestamp}] {message}\n')
        self.log_text.see(tk.END)
        print(f'[{timestamp}] {message}')
    
    def connect_robot(self):
        Config.SERIAL_PORT = self.port_var.get()
        if self.robot.connect():
            self.status_var.set('已连接')
            self.status_label.config(fg='green')
            self.connect_btn.config(state=tk.DISABLED)
            self.disconnect_btn.config(state=tk.NORMAL)
            self.log('机械手连接成功')
            
            for servo_name, servo_id in Config.ROBOT_ARM_SERVOS.items():
                if self.robot.test_servo(servo_id):
                    self.log(f'舵机 {servo_name} (ID: {servo_id}) 在线')
                else:
                    self.log(f'警告: 舵机 {servo_name} (ID: {servo_id}) 未响应')
        else:
            messagebox.showerror('错误', '连接机械手失败')
    
    def disconnect_robot(self):
        self.robot.disconnect()
        self.status_var.set('未连接')
        self.status_label.config(fg='red')
        self.connect_btn.config(state=tk.NORMAL)
        self.disconnect_btn.config(state=tk.DISABLED)
        self.log('机械手已断开')
    
    def on_servo_change(self, servo_name, var, label):
        angle = int(var.get())
        label.config(text=f'{angle}°')
        if self.robot.connected:
            self.robot.set_servo_angle(servo_name, angle)
    
    def home_position(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        self.robot.home_position()
        
        home_angles = {
            'base': 180,
            'shoulder': 90,
            'elbow': 90,
            'wrist': 180,
            'gripper': 90
        }
        
        for servo_name, angle in home_angles.items():
            if servo_name in self.servo_vars:
                self.servo_vars[servo_name]['var'].set(angle)
                self.servo_vars[servo_name]['label'].config(text=f'{angle}°')
        
        self.log('机械手回到原点')
    
    def grasp(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        self.robot.grasp()
        
        grip_angle = 135
        if 'gripper' in self.servo_vars:
            self.servo_vars['gripper']['var'].set(grip_angle)
            self.servo_vars['gripper']['label'].config(text=f'{grip_angle}°')
        
        self.log('执行抓取动作')
    
    def release(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        self.robot.release()
        
        grip_angle = 90
        if 'gripper' in self.servo_vars:
            self.servo_vars['gripper']['var'].set(grip_angle)
            self.servo_vars['gripper']['label'].config(text=f'{grip_angle}°')
        
        self.log('执行释放动作')
    
    def analyze_scene(self):
        if not Config.ENABLE_VISION:
            messagebox.showinfo('提示', '视觉系统已禁用')
            return
        
        if not VISION_AVAILABLE or not self.vision:
            messagebox.showinfo('提示', '视觉模块未正确加载，请检查依赖库')
            return
        
        self.log('正在分析场景...')
        threading.Thread(target=self._analyze_scene_thread, daemon=True).start()
    
    def _analyze_scene_thread(self):
        if self.vision.start_camera():
            result = self.vision.analyze_scene()
            if result:
                self.log(f'场景分析结果: {result}')
                self.current_context = result
            self.vision.stop_camera()
    
    def voice_command(self):
        if not Config.ENABLE_SPEECH:
            messagebox.showinfo('提示', '语音系统已禁用')
            return
        
        if not SPEECH_AVAILABLE or not self.speech:
            messagebox.showinfo('提示', '语音模块未正确加载，请检查依赖库')
            return
        
        self.log('请说话...')
        threading.Thread(target=self._voice_command_thread, daemon=True).start()
    
    def _voice_command_thread(self):
        command = self.speech.recognize_command(self.current_context)
        if command:
            self.log(f'识别到指令: {json.dumps(command, ensure_ascii=False)}')
            if self.robot.connected:
                self.robot.execute_action(command)
    
    def toggle_auto(self):
        if not Config.ENABLE_AUTO_EXECUTION:
            messagebox.showinfo('提示', '自动执行功能已禁用')
            return
        
        self.auto_executing = not self.auto_executing
        if self.auto_executing:
            self.auto_btn.config(text='停止自动')
            self.log('自动执行已启动')
            threading.Thread(target=self._auto_execute_thread, daemon=True).start()
        else:
            self.auto_btn.config(text='自动执行')
            self.log('自动执行已停止')
    
    def _auto_execute_thread(self):
        while self.auto_executing:
            time.sleep(1)
    
    def on_closing(self):
        self.auto_executing = False
        if self.robot.connected:
            self.robot.disconnect()
        if self.vision.cap:
            self.vision.stop_camera()
        self.root.destroy()

if __name__ == '__main__':
    root = tk.Tk()
    app = RobotArmController(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()
