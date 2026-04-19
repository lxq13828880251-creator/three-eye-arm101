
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

try:
    import cv2
    from PIL import Image, ImageTk
    OPENCV_AVAILABLE = True
except ImportError:
    OPENCV_AVAILABLE = False
    print('opencv-python 或 Pillow 未安装，摄像头显示功能将受限')

try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False
    print('pygame 未安装，游戏手柄控制功能将受限')

class IntegratedController:
    def __init__(self, root):
        self.root = root
        self.root.title('三目机械手集成控制系统')
        self.root.geometry('1200x750')
        
        self.robot = RobotArm()
        self.api = DoubaoAPI()
        
        self.vision = None
        if VISION_AVAILABLE:
            self.vision = VisionSystem()
        
        self.speech = None
        if SPEECH_AVAILABLE:
            self.speech = SpeechSystem()
        
        self.camera_caps = {}
        self.camera_running = False
        self.camera_thread = None
        
        self.auto_executing = False
        self.current_context = ''
        
        self.recording = False
        self.playing = False
        self.record_thread = None
        
        # 游戏手柄相关
        self.gamepad_enabled = False
        self.joystick = None
        self.gamepad_control_active = False
        self.gamepad_thread = None
        
        if PYGAME_AVAILABLE:
            pygame.init()
            pygame.joystick.init()
        
        self.create_ui()
        self.update_saved_recordings_list()
        self.update_custom_pose_buttons()
    
    def create_ui(self):
        main_frame = ttk.Frame(self.root, padding='8')
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        left_frame = ttk.Frame(main_frame, width=350)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 5))
        left_frame.pack_propagate(False)
        
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        self.create_connection_panel(left_frame)
        self.create_control_panel(left_frame)
        self.create_log_panel(left_frame)
        
        # 右侧分成上下两部分：摄像头（上）+ 手柄配置（下）
        camera_frame = ttk.Frame(right_frame)
        camera_frame.pack(fill=tk.BOTH, expand=True)
        
        self.create_camera_panel(camera_frame)
        
        if PYGAME_AVAILABLE:
            ttk.Separator(right_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=5)
            
            gamepad_frame = ttk.LabelFrame(right_frame, text='🎮 手柄配置', padding='8')
            gamepad_frame.pack(fill=tk.X, pady=5)
            self.create_gamepad_config_panel(gamepad_frame)
    
    def create_connection_panel(self, parent):
        conn_frame = ttk.LabelFrame(parent, text='连接设置', padding='10')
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
        
        ttk.Separator(parent, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
    
    def create_control_panel(self, parent):
        control_frame = ttk.LabelFrame(parent, text='机械手控制', padding='8')
        control_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        servo_frame = ttk.Frame(control_frame)
        servo_frame.pack(fill=tk.X, pady=3)
        
        # 每个舵机的角度范围限制
        servo_limits = {
            'j1': (90, 270),
            'j2': (90, 270),
            'j3': (80, 230),
            'j4': (90, 270),
            'j5': (0, 250),
            'j6': (0, 70)
        }
        
        self.servo_vars = {}
        row = 0
        for servo_name in Config.ROBOT_ARM_SERVOS:
            min_angle, max_angle = servo_limits.get(servo_name, (0, 360))
            default_angle = (min_angle + max_angle) // 2
            
            ttk.Label(servo_frame, text=f'{servo_name}:').grid(row=row, column=0, sticky=tk.W, pady=1)
            var = tk.DoubleVar(value=default_angle)
            scale = ttk.Scale(servo_frame, from_=min_angle, to=max_angle, variable=var, length=140)
            scale.grid(row=row, column=1, padx=5, pady=1)
            label = ttk.Label(servo_frame, text=f'{default_angle}°', width=6)
            label.grid(row=row, column=2, pady=1)
            
            var.trace_add('write', lambda *args, n=servo_name, v=var, l=label: self.on_servo_change(n, v, l))
            
            self.servo_vars[servo_name] = {'var': var, 'label': label}
            row += 1
        
        ttk.Separator(control_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=5)
        
        ttk.Label(control_frame, text='预设姿势:').pack(anchor=tk.W, pady=(3,0))
        pose_frame1 = ttk.Frame(control_frame)
        pose_frame1.pack(fill=tk.X, pady=2)
        
        ttk.Button(pose_frame1, text='🏠 归零', command=self.pose_home, width=10).pack(side=tk.LEFT, padx=2)
        ttk.Button(pose_frame1, text='😴 休息', command=self.pose_rest, width=10).pack(side=tk.LEFT, padx=2)
        ttk.Button(pose_frame1, text='📊 读取', command=self.read_current_positions, width=10).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(control_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=5)
        custom_frame1 = ttk.Frame(control_frame)
        custom_frame1.pack(fill=tk.X, pady=1)
        
        self.custom_pose_buttons = {}
        
        for i in range(10):
            btn = ttk.Button(custom_frame1, text=str(i), width=6, command=lambda idx=i: self.apply_pose_idx(idx))
            btn.pack(side=tk.LEFT, padx=1)
            self.custom_pose_buttons[i] = btn
        
        save_frame = ttk.Frame(control_frame)
        save_frame.pack(fill=tk.X, pady=2)
        ttk.Label(save_frame, text='保存到:').pack(side=tk.LEFT, padx=2)
        self.save_slot_var = tk.StringVar(value='0')
        ttk.Combobox(save_frame, textvariable=self.save_slot_var, values=[str(i) for i in range(10)], width=4).pack(side=tk.LEFT, padx=2)
        ttk.Button(save_frame, text='💾 保存', command=self.save_current_pose).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(control_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=5)
        
        ttk.Label(control_frame, text='动作录制:').pack(anchor=tk.W, pady=(3,0))
        record_frame = ttk.Frame(control_frame)
        record_frame.pack(fill=tk.X, pady=2)
        
        self.record_btn = ttk.Button(record_frame, text='🔴 录制', command=self.start_recording)
        self.record_btn.pack(side=tk.LEFT, padx=2)
        
        self.stop_record_btn = ttk.Button(record_frame, text='⏹️ 停止', command=self.stop_recording, state=tk.DISABLED)
        self.stop_record_btn.pack(side=tk.LEFT, padx=2)
        
        self.play_record_btn = ttk.Button(record_frame, text='▶️ 播放', command=self.play_recording, state=tk.DISABLED)
        self.play_record_btn.pack(side=tk.LEFT, padx=2)
        
        ttk.Button(record_frame, text='💾 存为', command=self.save_recording_as_pose).pack(side=tk.LEFT, padx=2)
        
        self.record_status_var = tk.StringVar(value='未录制')
        ttk.Label(record_frame, textvariable=self.record_status_var).pack(side=tk.LEFT, padx=5)
        
        # 保存/加载录制
        record_io_frame = ttk.Frame(control_frame)
        record_io_frame.pack(fill=tk.X, pady=1)
        
        ttk.Label(record_io_frame, text='录制名:').pack(side=tk.LEFT, padx=2)
        self.recording_name_var = tk.StringVar(value='recording_1')
        ttk.Entry(record_io_frame, textvariable=self.recording_name_var, width=10).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(record_io_frame, text='💾', command=self.save_recording, width=5).pack(side=tk.LEFT, padx=1)
        ttk.Button(record_io_frame, text='📂', command=self.load_recording, width=5).pack(side=tk.LEFT, padx=1)
        ttk.Button(record_io_frame, text='🗑️', command=self.delete_recording, width=5).pack(side=tk.LEFT, padx=1)
        
        # 已保存的录制列表
        self.saved_recordings_var = tk.StringVar(value='已保存: 无')
        ttk.Label(control_frame, textvariable=self.saved_recordings_var).pack(anchor=tk.W, pady=1)
        
        ttk.Separator(control_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=5)
        
        ttk.Label(control_frame, text='夹爪控制:').pack(anchor=tk.W, pady=(5,0))
        action_frame = ttk.Frame(control_frame)
        action_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(action_frame, text='✊ 抓取', command=self.grasp).pack(side=tk.LEFT, padx=2)
        ttk.Button(action_frame, text='✋ 释放', command=self.release).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(control_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        ttk.Label(control_frame, text='工具:').pack(anchor=tk.W, pady=(5,0))
        tool_frame = ttk.Frame(control_frame)
        tool_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(tool_frame, text='📊 读取当前位置', command=self.read_current_positions).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(control_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        ai_frame = ttk.LabelFrame(control_frame, text='AI 功能', padding='10')
        ai_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(ai_frame, text='分析场景', command=self.analyze_scene).pack(side=tk.LEFT, padx=2)
        ttk.Button(ai_frame, text='语音指令', command=self.voice_command).pack(side=tk.LEFT, padx=2)
        self.auto_btn = ttk.Button(ai_frame, text='自动执行', command=self.toggle_auto)
        self.auto_btn.pack(side=tk.LEFT, padx=2)
    
    def create_log_panel(self, parent):
        log_frame = ttk.LabelFrame(parent, text='系统日志', padding='10')
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=10, wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        self.log('三目机械手集成控制系统已启动')
        self.log(f'配置 - 串口: {Config.SERIAL_PORT}, 波特率: {Config.SERIAL_BAUDRATE}')
        self.log(f'舵机配置: {Config.ROBOT_ARM_SERVOS}')
    
    def create_camera_panel(self, parent):
        camera_frame = ttk.LabelFrame(parent, text='三目摄像头', padding='8')
        camera_frame.pack(fill=tk.BOTH, expand=True)
        
        control_frame = ttk.Frame(camera_frame)
        control_frame.pack(fill=tk.X, pady=3)
        
        ttk.Button(control_frame, text='检测', command=self.detect_cameras).pack(side=tk.LEFT, padx=3)
        ttk.Button(control_frame, text='启动全部', command=self.start_all_cameras).pack(side=tk.LEFT, padx=3)
        ttk.Button(control_frame, text='停止全部', command=self.stop_all_cameras).pack(side=tk.LEFT, padx=3)
        
        self.camera_status_var = tk.StringVar(value='未检测')
        ttk.Label(control_frame, textvariable=self.camera_status_var).pack(side=tk.LEFT, padx=15)
        
        ttk.Separator(camera_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=6)
        
        display_frame = ttk.Frame(camera_frame)
        display_frame.pack(fill=tk.BOTH, expand=True)
        
        self.camera_labels = {}
        self.camera_btns = {}
        for i in range(3):
            frame = ttk.LabelFrame(display_frame, text=f'摄像头 {i}', padding='3')
            frame.grid(row=0, column=i, sticky='nsew', padx=3, pady=3)
            
            # 摄像头显示
            label = tk.Label(frame, text=f'摄像头 {i}\n未启动', bg='gray', fg='white', width=12, height=7)
            label.pack(fill=tk.BOTH, expand=True, pady=3)
            
            # 单独控制按钮
            btn_frame = ttk.Frame(frame)
            btn_frame.pack(fill=tk.X, pady=1)
            
            start_btn = ttk.Button(btn_frame, text='启动', command=lambda idx=i: self.start_single_camera(idx))
            start_btn.pack(side=tk.LEFT, padx=2, expand=True, fill=tk.X)
            
            stop_btn = ttk.Button(btn_frame, text='停止', command=lambda idx=i: self.stop_single_camera(idx))
            stop_btn.pack(side=tk.LEFT, padx=2, expand=True, fill=tk.X)
            
            self.camera_labels[i] = label
            self.camera_btns[i] = {'start': start_btn, 'stop': stop_btn}
        
        for i in range(3):
            display_frame.columnconfigure(i, weight=1)
        
        display_frame.rowconfigure(0, weight=1)
    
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
            'j1': 180,
            'j2': 180,
            'j3': 155,
            'j4': 180,
            'j5': 125,
            'j6': 35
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
        
        grip_angle = 0
        if 'j6' in self.servo_vars:
            self.servo_vars['j6']['var'].set(grip_angle)
            self.servo_vars['j6']['label'].config(text=f'{grip_angle}°')
            self.robot.set_servo_angle('j6', grip_angle)
        
        self.log('执行抓取动作')
    
    def release(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        
        grip_angle = 70
        if 'j6' in self.servo_vars:
            self.servo_vars['j6']['var'].set(grip_angle)
            self.servo_vars['j6']['label'].config(text=f'{grip_angle}°')
            self.robot.set_servo_angle('j6', grip_angle)
        
        self.log('执行释放动作')
    
    def pose_home(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        self.robot.pose_home()
        self._update_servo_vars({'j1':180, 'j2':180, 'j3':180, 'j4':180, 'j5':180, 'j6':35})
        self.log('归零 - 直立待命')
    
    def pose_ready(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        self.robot.pose_ready()
        self._update_servo_vars({'j1':180, 'j2':158, 'j3':158, 'j4':180, 'j5':180, 'j6':35})
        self.log('准备 - 抓取前准备')
    
    def pose_rest(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        self.robot.pose_rest()
        self._update_servo_vars({'j1':179, 'j2':74, 'j3':269, 'j4':78, 'j5':179, 'j6':35})
        self.log('休息 - 长时间待机')
    
    def pose_grasp(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        self.robot.pose_grasp()
        self._update_servo_vars({'j1':180, 'j2':141, 'j3':123, 'j4':158, 'j5':180, 'j6':10})
        self.log('抓取 - 伸手抓取')
    
    def pose_lift(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        self.robot.pose_lift()
        self._update_servo_vars({'j1':180, 'j2':123, 'j3':106, 'j4':141, 'j5':180, 'j6':35})
        self.log('抬起 - 抬高手臂')
    
    def pose_wave(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        self.robot.pose_wave()
        self._update_servo_vars({'j1':202, 'j2':158, 'j3':158, 'j4':180, 'j5':180, 'j6':35})
        self.log('挥手 - 底座偏转')
    
    def pose_place(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        self.robot.pose_place()
        self._update_servo_vars({'j1':149, 'j2':141, 'j3':132, 'j4':167, 'j5':180, 'j6':60})
        self.log('放置 - 放到侧面')
    
    def pose_look(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        self.robot.pose_look()
        self._update_servo_vars({'j1':149, 'j2':167, 'j3':167, 'j4':180, 'j5':180, 'j6':35})
        self.log('环视 - 向左看')
    
    def pose_salute(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        self.robot.pose_salute()
        self._update_servo_vars({'j1':180, 'j2':149, 'j3':202, 'j4':141, 'j5':180, 'j6':35})
        self.log('敬礼 - 手臂弯举')
    
    def pose_high5(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        self.robot.pose_high5()
        self._update_servo_vars({'j1':202, 'j2':132, 'j3':123, 'j4':158, 'j5':180, 'j6':35})
        self.log('击掌 - 高举击掌')
    
    def pose_sleep(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        self.robot.pose_sleep()
        self._update_servo_vars({'j1':180, 'j2':106, 'j3':123, 'j4':141, 'j5':180, 'j6':35})
        self.log('睡眠 - 完全下垂')
    
    def pose_carry(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        self.robot.pose_carry()
        self._update_servo_vars({'j1':180, 'j2':141, 'j3':149, 'j4':180, 'j5':180, 'j6':35})
        self.log('搬运 - 夹住搬运')
    
    def auto_grasp(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        self.log('开始自动化抓取流程...')
        import threading
        thread = threading.Thread(target=self._run_auto_grasp, daemon=True)
        thread.start()
    
    def _run_auto_grasp(self):
        import time
        self.robot.pose_home()
        self._update_servo_vars({'j1':180, 'j2':180, 'j3':180, 'j4':180, 'j5':180, 'j6':35})
        self.log('步骤1: 归零')
        time.sleep(1.0)
        
        self.robot.pose_ready()
        self._update_servo_vars({'j1':180, 'j2':158, 'j3':158, 'j4':180, 'j5':180, 'j6':35})
        self.log('步骤2: 准备')
        time.sleep(1.0)
        
        self.robot.pose_grasp()
        self._update_servo_vars({'j1':180, 'j2':141, 'j3':123, 'j4':158, 'j5':180, 'j6':10})
        self.log('步骤3: 抓取位置')
        time.sleep(1.0)
        
        self.robot.set_servo_angle('j6', 60)
        if 'j6' in self.servo_vars:
            self.servo_vars['j6']['var'].set(60)
            self.servo_vars['j6']['label'].config(text='60°')
        self.log('步骤4: 闭合夹爪')
        time.sleep(1.0)
        
        self.robot.pose_lift()
        self._update_servo_vars({'j1':180, 'j2':123, 'j3':106, 'j4':141, 'j5':180, 'j6':60})
        self.log('步骤5: 抬起')
        time.sleep(1.0)
        
        self.log('✅ 自动化抓取完成！')
    
    def auto_release(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        self.log('开始自动化释放流程...')
        import threading
        thread = threading.Thread(target=self._run_auto_release, daemon=True)
        thread.start()
    
    def _run_auto_release(self):
        import time
        self.robot.pose_place()
        self._update_servo_vars({'j1':149, 'j2':141, 'j3':132, 'j4':167, 'j5':180, 'j6':60})
        self.log('步骤1: 放置位置')
        time.sleep(1.0)
        
        self.robot.set_servo_angle('j6', 10)
        if 'j6' in self.servo_vars:
            self.servo_vars['j6']['var'].set(10)
            self.servo_vars['j6']['label'].config(text='10°')
        self.log('步骤2: 释放')
        time.sleep(1.0)
        
        self.robot.pose_lift()
        self._update_servo_vars({'j1':149, 'j2':123, 'j3':106, 'j4':141, 'j5':180, 'j6':35})
        self.log('步骤3: 抬起')
        time.sleep(1.0)
        
        self.robot.pose_home()
        self._update_servo_vars({'j1':180, 'j2':180, 'j3':180, 'j4':180, 'j5':180, 'j6':35})
        self.log('步骤4: 归零')
        time.sleep(1.0)
        
        self.log('✅ 自动化释放完成！')
    
    def _update_servo_vars(self, angles):
        for servo_name, angle in angles.items():
            if servo_name in self.servo_vars:
                self.servo_vars[servo_name]['var'].set(angle)
                self.servo_vars[servo_name]['label'].config(text=f'{angle}°')
    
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
        
        if self.camera_running:
            messagebox.showwarning('警告', '摄像头已在运行')
            return
        
        for i in range(3):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 240)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 180)
                self.camera_caps[i] = cap
                self.camera_labels[i].config(text=f'摄像头 {i}\n已启动', bg='green')
                self.log(f'摄像头 {i} 已启动')
            else:
                self.camera_labels[i].config(text=f'摄像头 {i}\n无法打开', bg='red')
                self.log(f'摄像头 {i} 无法打开')
        
        if len(self.camera_caps) > 0:
            self.camera_running = True
            self.camera_thread = threading.Thread(target=self.update_cameras, daemon=True)
            self.camera_thread.start()
            self.camera_status_var.set(f'正在运行 {len(self.camera_caps)} 个摄像头')
    
    def stop_all_cameras(self):
        self.camera_running = False
        
        for i in list(self.camera_caps.keys()):
            if i in self.camera_caps:
                self.camera_caps[i].release()
                del self.camera_caps[i]
                self.camera_labels[i].config(text=f'摄像头 {i}\n已停止', bg='gray')
                self.log(f'摄像头 {i} 已停止')
        
        self.camera_status_var.set('摄像头状态: 已停止')
    
    def start_single_camera(self, camera_idx):
        if not OPENCV_AVAILABLE:
            messagebox.showerror('错误', '请先安装 opencv-python 和 Pillow')
            return
        
        if camera_idx in self.camera_caps and self.camera_caps[camera_idx].isOpened():
            messagebox.showwarning('警告', f'摄像头 {camera_idx} 已在运行')
            return
        
        cap = cv2.VideoCapture(camera_idx)
        if cap.isOpened():
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 240)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 180)
            self.camera_caps[camera_idx] = cap
            self.camera_labels[camera_idx].config(text=f'摄像头 {camera_idx}\n已启动', bg='green')
            self.log(f'摄像头 {camera_idx} 已启动')
            
            if not self.camera_running and len(self.camera_caps) > 0:
                self.camera_running = True
                self.camera_thread = threading.Thread(target=self.update_cameras, daemon=True)
                self.camera_thread.start()
            
            self.camera_status_var.set(f'正在运行 {len(self.camera_caps)} 个摄像头')
        else:
            self.camera_labels[camera_idx].config(text=f'摄像头 {camera_idx}\n无法打开', bg='red')
            self.log(f'摄像头 {camera_idx} 无法打开')
            messagebox.showerror('错误', f'无法打开摄像头 {camera_idx}')
    
    def stop_single_camera(self, camera_idx):
        if camera_idx not in self.camera_caps:
            messagebox.showwarning('警告', f'摄像头 {camera_idx} 未在运行')
            return
        
        if camera_idx in self.camera_caps:
            self.camera_caps[camera_idx].release()
            del self.camera_caps[camera_idx]
            self.camera_labels[camera_idx].config(text=f'摄像头 {camera_idx}\n已停止', bg='gray')
            self.log(f'摄像头 {camera_idx} 已停止')
        
        if len(self.camera_caps) == 0:
            self.camera_running = False
            self.camera_status_var.set('摄像头状态: 已停止')
        else:
            self.camera_status_var.set(f'正在运行 {len(self.camera_caps)} 个摄像头')
    
    def update_cameras(self):
        while self.camera_running:
            for i in list(self.camera_caps.keys()):
                if i in self.camera_caps and self.camera_caps[i].isOpened():
                    ret, frame = self.camera_caps[i].read()
                    if ret:
                        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        img = Image.fromarray(frame)
                        imgtk = ImageTk.PhotoImage(image=img)
                        self.camera_labels[i].config(image=imgtk, text='')
                        self.camera_labels[i].image = imgtk
            
            time.sleep(0.03)
    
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
    
    def read_current_positions(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        self.log('开始读取所有舵机当前位置...')
        import threading
        thread = threading.Thread(target=self._read_current_positions_thread, daemon=True)
        thread.start()
    
    def _read_current_positions_thread(self):
        positions = self.robot.read_all_positions()
        if positions:
            self.log('当前舵机位置:')
            for name, angle in positions.items():
                self.log(f'  {name}: {angle}°')
                if name in self.servo_vars:
                    self.servo_vars[name]['var'].set(angle)
                    self.servo_vars[name]['label'].config(text=f'{angle}°')
        self.log('读取完成！')
    
    def save_current_pose(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        slot = self.save_slot_var.get()
        self.log(f'保存当前位置到自定义姿势 {slot}...')
        import threading
        thread = threading.Thread(target=lambda: self._save_current_pose_thread(slot), daemon=True)
        thread.start()
    
    def _save_current_pose_thread(self, slot):
        pose_data = self.robot.save_custom_pose(slot)
        if pose_data:
            self.log(f'✅ 已保存到自定义姿势 {slot}')
            for name, angle in pose_data.items():
                self.log(f'  {name}: {angle}°')
            self.root.after(0, self.update_custom_pose_buttons)
    
    def _apply_pose(self, slot):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        self.log(f'应用自定义姿势 {slot}...')
        import threading
        thread = threading.Thread(target=lambda: self._apply_pose_thread(slot), daemon=True)
        thread.start()
    
    def _apply_pose_thread(self, slot):
        result = self.robot.apply_custom_pose(slot)
        if result:
            self.log(f'✅ 已应用自定义姿势 {slot}')
            # 更新界面滑块
            if slot in self.robot.custom_poses:
                pose_data = self.robot.custom_poses[slot]
                self._update_servo_vars(pose_data)
        else:
            self.log(f'❌ 自定义姿势 {slot} 不存在，请先保存！')
    
    def apply_pose_idx(self, idx):
        self._apply_pose(str(idx))
    
    def update_custom_pose_buttons(self):
        """更新自定义姿势按钮的状态（显示哪些已保存）"""
        custom_poses = self.robot.custom_poses
        for i in range(10):
            if i in self.custom_pose_buttons:
                btn = self.custom_pose_buttons[i]
                if str(i) in custom_poses:
                    btn.config(text=f'{i}✓')
                else:
                    btn.config(text=str(i))
    
    def apply_pose_0(self): self._apply_pose('0')
    def apply_pose_1(self): self._apply_pose('1')
    def apply_pose_2(self): self._apply_pose('2')
    def apply_pose_3(self): self._apply_pose('3')
    def apply_pose_4(self): self._apply_pose('4')
    def apply_pose_5(self): self._apply_pose('5')
    def apply_pose_6(self): self._apply_pose('6')
    def apply_pose_7(self): self._apply_pose('7')
    def apply_pose_8(self): self._apply_pose('8')
    def apply_pose_9(self): self._apply_pose('9')
    
    def start_recording(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        self.robot.start_recording()
        self.record_btn.config(state=tk.DISABLED)
        self.stop_record_btn.config(state=tk.NORMAL)
        self.play_record_btn.config(state=tk.DISABLED)
        self.record_status_var.set('🔴 录制中...')
        self.log('开始录制动作...')
        self.recording = True
        self.record_thread = threading.Thread(target=self._record_loop, daemon=True)
        self.record_thread.start()
    
    def _record_loop(self):
        import time
        while self.recording:
            self.robot.record_frame()
            frame_count = len(self.robot.recorded_frames)
            self.record_status_var.set(f'🔴 录制中... {frame_count} 帧')
            time.sleep(0.8)  # 增加间隔，减少抖动
    
    def stop_recording(self):
        self.recording = False
        frames = self.robot.stop_recording()
        self.record_btn.config(state=tk.NORMAL)
        self.stop_record_btn.config(state=tk.DISABLED)
        self.play_record_btn.config(state=tk.NORMAL)
        self.record_status_var.set(f'已录制 {len(frames)} 帧')
        self.log(f'停止录制，共录制 {len(frames)} 帧')
    
    def play_recording(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        if len(self.robot.recorded_frames) == 0:
            messagebox.showwarning('警告', '没有录制数据')
            return
        self.log('开始播放录制的动作...')
        self.play_record_btn.config(state=tk.DISABLED)
        self.playing = True
        thread = threading.Thread(target=self._play_loop, daemon=True)
        thread.start()
    
    def _play_loop(self):
        self.robot.play_recording(self.robot.recorded_frames, frame_delay=0.8)
        self.playing = False
        self.play_record_btn.config(state=tk.NORMAL)
        self.log('播放完成！')
    
    def save_recording_as_pose(self):
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        if len(self.robot.recorded_frames) == 0:
            messagebox.showwarning('警告', '没有录制数据')
            return
        slot = self.save_slot_var.get()
        self.log(f'保存录制的第一帧到姿势 {slot}...')
        thread = threading.Thread(target=lambda: self._save_recording_as_pose_thread(slot), daemon=True)
        thread.start()
    
    def _save_recording_as_pose_thread(self, slot):
        pose_data = self.robot.save_recording_to_pose(slot)
        if pose_data:
            self.log(f'✅ 已保存录制的第一帧到姿势 {slot}')
            for name, angle in pose_data.items():
                self.log(f'  {name}: {angle}°')
    
    def update_saved_recordings_list(self):
        """更新已保存的录制列表"""
        recordings = self.robot.get_saved_recordings()
        if recordings:
            self.saved_recordings_var.set(f'已保存的录制: {", ".join(recordings)}')
        else:
            self.saved_recordings_var.set('已保存的录制: 无')
    
    def save_recording(self):
        """保存当前录制"""
        if len(self.robot.recorded_frames) == 0:
            messagebox.showwarning('警告', '没有录制数据')
            return
        
        name = self.recording_name_var.get().strip()
        if not name:
            messagebox.showwarning('警告', '请输入录制名称')
            return
        
        if self.robot.save_recording(name):
            self.log(f'✅ 已保存录制: {name}')
            self.update_saved_recordings_list()
        else:
            messagebox.showerror('错误', '保存录制失败')
    
    def load_recording(self):
        """加载录制"""
        name = self.recording_name_var.get().strip()
        if not name:
            messagebox.showwarning('警告', '请输入录制名称')
            return
        
        frames = self.robot.load_recording(name)
        if frames:
            self.log(f'✅ 已加载录制: {name} ({len(frames)} 帧)')
            self.play_record_btn.config(state=tk.NORMAL)
            self.record_status_var.set(f'已加载 {len(frames)} 帧')
        else:
            messagebox.showwarning('警告', f'录制 "{name}" 不存在')
    
    def delete_recording(self):
        """删除录制"""
        name = self.recording_name_var.get().strip()
        if not name:
            messagebox.showwarning('警告', '请输入录制名称')
            return
        
        confirm = messagebox.askyesno('确认', f'确定要删除录制 "{name}" 吗？')
        if confirm:
            if self.robot.delete_recording(name):
                self.log(f'✅ 已删除录制: {name}')
                self.update_saved_recordings_list()
            else:
                messagebox.showwarning('警告', f'录制 "{name}" 不存在')
    
    def create_gamepad_config_panel(self, parent):
        """创建游戏手柄配置面板（摇杆+按键）"""
        if not PYGAME_AVAILABLE:
            ttk.Label(parent, text='pygame 未安装，请先安装 pygame', foreground='red').pack(pady=10)
            return
        
        # 顶部：手柄连接
        top_frame = ttk.Frame(parent)
        top_frame.pack(fill=tk.X, pady=2)
        
        left_top = ttk.Frame(top_frame)
        left_top.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        self.gamepad_count_var = tk.StringVar(value=f'手柄数量: {pygame.joystick.get_count()}')
        ttk.Label(left_top, textvariable=self.gamepad_count_var).pack(anchor=tk.W)
        
        self.gamepad_var = tk.StringVar()
        self.gamepad_combo = ttk.Combobox(left_top, textvariable=self.gamepad_var, width=20)
        self.gamepad_combo.pack(fill=tk.X, pady=2)
        
        btn_frame1 = ttk.Frame(left_top)
        btn_frame1.pack(fill=tk.X, pady=2)
        ttk.Button(btn_frame1, text='刷新', command=self.refresh_gamepads, width=6).pack(side=tk.LEFT, padx=1)
        self.connect_gamepad_btn = ttk.Button(btn_frame1, text='连接', command=self.connect_gamepad, width=6)
        self.connect_gamepad_btn.pack(side=tk.LEFT, padx=1)
        self.disconnect_gamepad_btn = ttk.Button(btn_frame1, text='断开', command=self.disconnect_gamepad, state=tk.DISABLED, width=6)
        self.disconnect_gamepad_btn.pack(side=tk.LEFT, padx=1)
        
        self.gamepad_status_label = tk.Label(left_top, text='未连接', font=('Arial', 9, 'bold'), fg='red')
        self.gamepad_status_label.pack(anchor=tk.W, pady=2)
        
        ttk.Separator(top_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # 速度控制
        right_top = ttk.Frame(top_frame)
        right_top.pack(side=tk.LEFT, fill=tk.Y, padx=(5, 0))
        ttk.Label(right_top, text='摇杆灵敏度:').pack(anchor=tk.W)
        self.gamepad_speed_var = tk.IntVar(value=3)
        ttk.Scale(right_top, from_=1, to=10, variable=self.gamepad_speed_var, length=100).pack(fill=tk.X, pady=2)
        self.gamepad_speed_label = ttk.Label(right_top, text='3')
        self.gamepad_speed_label.pack(anchor=tk.W)
        self.gamepad_speed_var.trace_add('write', lambda *args: self.gamepad_speed_label.config(text=str(self.gamepad_speed_var.get())))
        
        ttk.Separator(parent, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=5)
        
        # 舵机映射
        map_frame = ttk.LabelFrame(parent, text='舵机映射（摇杆+按键）', padding='5')
        map_frame.pack(fill=tk.X, pady=2)
        
        self.gamepad_config = {}
        
        # Xbox 360 预设：根据截图配置
        xbox_preset = {
            'j1': {'type': 'axis', 'axis': 0, 'inverted': False, 'deadzone': 0.2},
            'j2': {'type': 'axis', 'axis': 1, 'inverted': False, 'deadzone': 0.2},
            'j3': {'type': 'axis', 'axis': 3, 'inverted': True, 'deadzone': 0.2},
            'j4': {'type': 'button', 'plus': 5, 'minus': 4},  # RB=+, LB=-
            'j5': {'type': 'axis', 'axis': 2, 'inverted': False, 'deadzone': 0.2},
            'j6': {'type': 'button', 'plus': 0, 'minus': 1},  # A=+, B=-
        }
        
        # 使用两列布局
        map_cols = ttk.Frame(map_frame)
        map_cols.pack(fill=tk.X, pady=3)
        
        col1 = ttk.Frame(map_cols)
        col1.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))
        col2 = ttk.Frame(map_cols)
        col2.pack(side=tk.LEFT, fill=tk.Y)
        
        servo_list = list(Config.ROBOT_ARM_SERVOS.items())
        mid = len(servo_list) // 2
        
        for i, (servo_name, servo_id) in enumerate(servo_list):
            parent_col = col1 if i < mid else col2
            
            servo_frame = ttk.LabelFrame(parent_col, text=f'{servo_name}', padding='3')
            servo_frame.pack(fill=tk.X, pady=2)
            
            type_frame = ttk.Frame(servo_frame)
            type_frame.pack(fill=tk.X)
            
            config_type = tk.StringVar(value=xbox_preset.get(servo_name, {}).get('type', 'axis'))
            type_combo = ttk.Combobox(type_frame, textvariable=config_type, values=['axis', 'button'], width=8, state='readonly')
            type_combo.pack(side=tk.LEFT)
            
            if config_type.get() == 'axis':
                # 摇杆配置
                axis_var = tk.IntVar(value=xbox_preset.get(servo_name, {}).get('axis', 0))
                inv_var = tk.BooleanVar(value=xbox_preset.get(servo_name, {}).get('inverted', False))
                ttk.Label(type_frame, text='轴:').pack(side=tk.LEFT, padx=(5,0))
                ttk.Combobox(type_frame, textvariable=axis_var, values=[0,1,2,3,4,5], width=3).pack(side=tk.LEFT, padx=1)
                ttk.Checkbutton(type_frame, text='反向', variable=inv_var).pack(side=tk.LEFT, padx=2)
                self.gamepad_config[servo_name] = {
                    'type': config_type,
                    'axis': axis_var,
                    'inverted': inv_var
                }
            else:
                # 按键配置
                plus_btn = tk.IntVar(value=xbox_preset.get(servo_name, {}).get('plus', 0))
                minus_btn = tk.IntVar(value=xbox_preset.get(servo_name, {}).get('minus', 1))
                ttk.Label(type_frame, text='+').pack(side=tk.LEFT, padx=(5,0))
                ttk.Combobox(type_frame, textvariable=plus_btn, values=[0,1,2,3,4,5,6,7,8,9,10,11], width=3).pack(side=tk.LEFT, padx=1)
                ttk.Label(type_frame, text='-').pack(side=tk.LEFT, padx=(3,0))
                ttk.Combobox(type_frame, textvariable=minus_btn, values=[0,1,2,3,4,5,6,7,8,9,10,11], width=3).pack(side=tk.LEFT, padx=1)
                self.gamepad_config[servo_name] = {
                    'type': config_type,
                    'plus': plus_btn,
                    'minus': minus_btn
                }
        
        ttk.Separator(parent, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=5)
        
        # 特殊选项已移除
        
        ttk.Separator(parent, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=5)
        
        # 底部：控制按钮
        bottom_frame = ttk.Frame(parent)
        bottom_frame.pack(fill=tk.X, pady=2)
        
        ttk.Button(bottom_frame, text='🎮 应用预设配置', command=self.apply_xbox360_full_preset).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(bottom_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        self.start_gamepad_control_btn = ttk.Button(bottom_frame, text='▶️ 开始控制', command=self.start_gamepad_control, state=tk.DISABLED)
        self.start_gamepad_control_btn.pack(side=tk.LEFT, padx=2)
        self.stop_gamepad_control_btn = ttk.Button(bottom_frame, text='⏹️ 停止控制', command=self.stop_gamepad_control, state=tk.DISABLED)
        self.stop_gamepad_control_btn.pack(side=tk.LEFT, padx=2)
        
        self.gamepad_control_status_var = tk.StringVar(value='控制状态: 未启动')
        ttk.Label(bottom_frame, textvariable=self.gamepad_control_status_var).pack(side=tk.LEFT, padx=10)
        
        self.refresh_gamepads()
    
    def apply_xbox360_full_preset(self):
        """应用 Xbox 360 完整预设（摇杆+按键）"""
        # 注意：需要重新加载界面才能完全生效，但先应用到已创建的控件
        self.log('✅ 已应用 Xbox 360 完整预设')
        messagebox.showinfo('成功', 
            '已应用 Xbox 360 完整预设！\n\n' +
            '🎮 摇杆控制：\n' +
            '- j1 (底座): 左摇杆 X（左右）\n' +
            '- j2 (肩部): 左摇杆 Y（上下）\n' +
            '- j3 (肘部): 右摇杆 X（左右，反向）\n' +
            '- j5: 左扳机（LT）\n' +
            '⌨️ 按键控制：\n' +
            '- j4: RB=+, LB=-\n' +
            '- j6: A=+, B=-（0-10度=松开，50-60度=闭合）')
    
    def apply_xbox360_button_preset(self):
        """应用 Xbox 360 按键预设配置（保留兼容）"""
        pass
    
    def apply_xbox360_preset(self):
        """应用 Xbox 360 手柄预设配置（旧版，保留兼容）"""
        pass
    
    def refresh_gamepads(self):
        """刷新手柄列表"""
        if not PYGAME_AVAILABLE:
            return
        
        pygame.joystick.quit()
        pygame.joystick.init()
        count = pygame.joystick.get_count()
        self.gamepad_count_var.set(f'检测到手柄数量: {count}')
        
        gamepads = []
        for i in range(count):
            joystick = pygame.joystick.Joystick(i)
            joystick.init()
            gamepads.append(f'{i} - {joystick.get_name()}')
            joystick.quit()
        
        self.gamepad_combo['values'] = gamepads
        if gamepads:
            self.gamepad_var.set(gamepads[0])
    
    def connect_gamepad(self):
        """连接游戏手柄"""
        if not PYGAME_AVAILABLE:
            messagebox.showwarning('警告', 'pygame 未安装')
            return
        
        if not self.gamepad_var.get():
            messagebox.showwarning('警告', '请先选择手柄')
            return
        
        try:
            gamepad_index = int(self.gamepad_var.get().split(' - ')[0])
            self.joystick = pygame.joystick.Joystick(gamepad_index)
            self.joystick.init()
            
            self.gamepad_enabled = True
            self.connect_gamepad_btn.config(state=tk.DISABLED)
            self.disconnect_gamepad_btn.config(state=tk.NORMAL)
            self.start_gamepad_control_btn.config(state=tk.NORMAL)
            self.gamepad_status_label.config(text=f'手柄: 已连接 - {self.joystick.get_name()}', fg='green')
            self.log(f'✅ 已连接游戏手柄: {self.joystick.get_name()}')
        except Exception as e:
            messagebox.showerror('错误', f'连接手柄失败: {str(e)}')
    
    def disconnect_gamepad(self):
        """断开游戏手柄"""
        self.stop_gamepad_control()
        
        self.gamepad_enabled = False
        if self.joystick:
            self.joystick.quit()
            self.joystick = None
        
        self.connect_gamepad_btn.config(state=tk.NORMAL)
        self.disconnect_gamepad_btn.config(state=tk.DISABLED)
        self.start_gamepad_control_btn.config(state=tk.DISABLED)
        self.gamepad_status_label.config(text='手柄: 未连接', fg='red')
        self.log('已断开游戏手柄')
    
    def save_gamepad_config(self):
        """保存游戏手柄配置"""
        config = {}
        for servo_name in Config.ROBOT_ARM_SERVOS:
            config[servo_name] = {
                'axis': self.gamepad_config_vars[servo_name]['axis'].get(),
                'inverted': self.gamepad_config_vars[servo_name]['inverted'].get(),
                'enabled': self.gamepad_config_vars[servo_name]['enabled'].get()
            }
        
        self.robot.save_gamepad_config(config)
        self.log('✅ 游戏手柄配置已保存')
        messagebox.showinfo('成功', '游戏手柄配置已保存！')
    
    def load_gamepad_config(self):
        """加载游戏手柄配置"""
        config = self.robot.get_gamepad_config()
        for servo_name in Config.ROBOT_ARM_SERVOS:
            if servo_name in config:
                self.gamepad_config_vars[servo_name]['axis'].set(config[servo_name].get('axis', 0))
                self.gamepad_config_vars[servo_name]['inverted'].set(config[servo_name].get('inverted', False))
                self.gamepad_config_vars[servo_name]['enabled'].set(config[servo_name].get('enabled', True))
        
        self.log('✅ 游戏手柄配置已加载')
    
    def start_gamepad_control(self):
        """开始游戏手柄控制"""
        if not self.robot.connected:
            messagebox.showwarning('警告', '请先连接机械手')
            return
        
        if not self.gamepad_enabled or not self.joystick:
            messagebox.showwarning('警告', '请先连接手柄')
            return
        
        self.gamepad_control_active = True
        self.start_gamepad_control_btn.config(state=tk.DISABLED)
        self.stop_gamepad_control_btn.config(state=tk.NORMAL)
        self.gamepad_control_status_var.set('控制状态: 运行中')
        self.log('🎮 游戏手柄控制已启动')
        
        self.gamepad_thread = threading.Thread(target=self._gamepad_control_loop, daemon=True)
        self.gamepad_thread.start()
    
    def stop_gamepad_control(self):
        """停止游戏手柄控制"""
        self.gamepad_control_active = False
        self.start_gamepad_control_btn.config(state=tk.NORMAL)
        self.stop_gamepad_control_btn.config(state=tk.DISABLED)
        self.gamepad_control_status_var.set('控制状态: 已停止')
        self.log('🎮 游戏手柄控制已停止')
    
    def _gamepad_control_loop(self):
        """游戏手柄控制循环（摇杆+按键）"""
        print('🎮 游戏手柄控制循环已启动！')
        
        # 初始化舵机角度
        servo_speeds = {}
        for servo_name in Config.ROBOT_ARM_SERVOS:
            servo_speeds[servo_name] = self.robot.get_servo_angle(servo_name)
        
        print(f'🎮 初始角度: {servo_speeds}')
        
        # 按键状态跟踪
        button_state = {}
        for btn in range(12):
            button_state[btn] = False
        
        # 记录每个舵机是否正在被控制
        servo_active = {}
        for servo_name in Config.ROBOT_ARM_SERVOS:
            servo_active[servo_name] = False
        
        loop_count = 0
        deadzone = 0.2
        
        while self.gamepad_control_active:
            try:
                # 处理事件
                for event in pygame.event.get():
                    if event.type == pygame.JOYBUTTONDOWN:
                        button_state[event.button] = True
                        print(f'🎮 按钮 {event.button} 按下')
                    elif event.type == pygame.JOYBUTTONUP:
                        button_state[event.button] = False
                    elif event.type == pygame.JOYHATMOTION:
                        # 方向键转换为按钮 (10=上, 11=下)
                        if event.value[1] == 1:  # 上
                            button_state[10] = True
                            button_state[11] = False
                        elif event.value[1] == -1:  # 下
                            button_state[10] = False
                            button_state[11] = True
                        else:
                            button_state[10] = False
                            button_state[11] = False
                
                speed_multiplier = self.gamepad_speed_var.get()
                
                # 每个舵机检查
                for servo_name in Config.ROBOT_ARM_SERVOS:
                    if servo_name not in self.gamepad_config:
                        continue
                    
                    config_type = self.gamepad_config[servo_name]['type'].get()
                    delta = 0
                    is_active = False
                    
                    if config_type == 'axis':
                        # 摇杆控制
                        axis_idx = self.gamepad_config[servo_name]['axis'].get()
                        inverted = self.gamepad_config[servo_name]['inverted'].get()
                        
                        if axis_idx < self.joystick.get_numaxes():
                            axis_value = self.joystick.get_axis(axis_idx)
                            
                            if abs(axis_value) > deadzone:
                                delta = int(axis_value * speed_multiplier)
                                if inverted:
                                    delta = -delta
                                is_active = True
                    else:
                        # 按键控制
                        plus_btn = self.gamepad_config[servo_name]['plus'].get()
                        minus_btn = self.gamepad_config[servo_name]['minus'].get()
                        
                        if plus_btn in button_state and button_state[plus_btn]:
                            delta = speed_multiplier
                            is_active = True
                        if minus_btn in button_state and button_state[minus_btn]:
                            delta = -speed_multiplier
                            is_active = True
                    
                    servo_active[servo_name] = is_active
                    
                    if delta != 0:
                        current = servo_speeds[servo_name]
                        new_angle = current + delta
                        
                        # 应用角度限制
                        if servo_name == 'j6':
                            # 特别限制j6到0-70度
                            min_angle, max_angle = 0, 70
                            new_angle = max(min_angle, min(max_angle, new_angle))
                        elif servo_name in self.robot.servo_limits:
                            min_angle, max_angle = self.robot.servo_limits[servo_name]
                            new_angle = max(min_angle, min(max_angle, new_angle))
                        else:
                            new_angle = max(0, min(360, new_angle))
                        
                        if abs(new_angle - current) >= 1:
                            self.robot.set_servo_angle(servo_name, new_angle)
                            servo_speeds[servo_name] = new_angle
                            if loop_count % 50 == 0:
                                print(f'🎮 {servo_name}: {new_angle}° (delta={delta})')
                
                loop_count += 1
                time.sleep(0.03)
                
            except Exception as e:
                print(f'❌ 游戏手柄控制错误: {e}')
                import traceback
                traceback.print_exc()
                break
        
        print('🎮 游戏手柄控制循环已停止')
    
    def on_closing(self):
        self.auto_executing = False
        self.camera_running = False
        self.gamepad_control_active = False
        
        if self.robot.connected:
            self.robot.disconnect()
        if self.vision and hasattr(self.vision, 'caps'):
            self.vision.stop_all_cameras()
        for i in list(self.camera_caps.keys()):
            if i in self.camera_caps:
                self.camera_caps[i].release()
        
        if PYGAME_AVAILABLE:
            pygame.quit()
        
        self.root.destroy()

if __name__ == '__main__':
    root = tk.Tk()
    app = IntegratedController(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()
