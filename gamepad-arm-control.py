
import pygame
import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'python-st3215'))
from st3215 import ST3215

# ARM101 舵机配置
ARM_SERVOS = {
    'j1': {'id': 2, 'name': '底座', 'angle': 180, 'min': 0, 'max': 360},
    'j2': {'id': 3, 'name': '肩部', 'angle': 90, 'min': 0, 'max': 180},
    'j3': {'id': 4, 'name': '肘部', 'angle': 90, 'min': 0, 'max': 180},
    'j4': {'id': 5, 'name': '手腕1', 'angle': 180, 'min': 0, 'max': 360},
    'j5': {'id': 6, 'name': '手腕2', 'angle': 90, 'min': 0, 'max': 180},
    'j6': {'id': 7, 'name': '夹爪', 'angle': 90, 'min': 0, 'max': 180}
}

class GamepadArmControl:
    def __init__(self, root):
        self.root = root
        self.root.title('ARM101 游戏手柄控制')
        self.root.geometry('800x700')
        
        self.running = False
        self.joystick = None
        self.servo = None
        self.servo_connected = False
        self.selected_servo = 'j1'
        self.servo_angles = {}
        
        for key in ARM_SERVOS:
            self.servo_angles[key] = ARM_SERVOS[key]['angle']
        
        pygame.init()
        pygame.joystick.init()
        
        self.create_ui()
        self.refresh_gamepads()
        self.update()
    
    def create_ui(self):
        main_frame = ttk.Frame(self.root, padding='10')
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        servo_frame = ttk.LabelFrame(main_frame, text='舵机设置', padding='10')
        servo_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(servo_frame, text='串口:').grid(row=0, column=0, sticky=tk.W, pady=5)
        self.port_var = tk.StringVar(value='COM3')
        ttk.Entry(servo_frame, textvariable=self.port_var, width=20).grid(row=0, column=1, sticky=tk.W, pady=5)
        
        ttk.Button(servo_frame, text='连接舵机', command=self.connect_servo).grid(row=0, column=2, padx=5, pady=5)
        ttk.Button(servo_frame, text='断开舵机', command=self.disconnect_servo, state=tk.DISABLED).grid(row=0, column=3, padx=5, pady=5)
        ttk.Button(servo_frame, text='测试所有舵机', command=self.test_all_servos).grid(row=0, column=4, padx=5, pady=5)
        
        gamepad_frame = ttk.LabelFrame(main_frame, text='游戏手柄设置', padding='10')
        gamepad_frame.pack(fill=tk.X, pady=5)
        
        self.gamepad_count_var = tk.StringVar(value=f'检测到手柄数量: {pygame.joystick.get_count()}')
        ttk.Label(gamepad_frame, textvariable=self.gamepad_count_var).pack(anchor=tk.W)
        
        self.gamepad_var = tk.StringVar()
        self.gamepad_combo = ttk.Combobox(gamepad_frame, textvariable=self.gamepad_var, width=40)
        self.gamepad_combo.pack(fill=tk.X, pady=5)
        
        ttk.Button(gamepad_frame, text='刷新手柄列表', command=self.refresh_gamepads).pack(pady=5)
        
        status_frame = ttk.LabelFrame(main_frame, text='状态', padding='10')
        status_frame.pack(fill=tk.X, pady=5)
        
        self.servo_status_label = tk.Label(status_frame, text='舵机: 未连接', font=('Arial', 12, 'bold'), fg='red', bg='#f0f0f0')
        self.servo_status_label.pack(anchor=tk.W, fill=tk.X, pady=5)
        
        self.gamepad_status_label = tk.Label(status_frame, text='手柄: 未连接', font=('Arial', 12, 'bold'), fg='red', bg='#f0f0f0')
        self.gamepad_status_label.pack(anchor=tk.W, fill=tk.X, pady=5)
        
        control_frame = ttk.LabelFrame(main_frame, text='舵机控制', padding='10')
        control_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        ttk.Label(control_frame, text='选择控制的舵机:').pack(anchor=tk.W)
        self.servo_combo = ttk.Combobox(control_frame, width=30)
        servo_list = [f'{k} - {v["name"]} (ID={v["id"]})' for k, v in ARM_SERVOS.items()]
        self.servo_combo['values'] = servo_list
        self.servo_combo.current(0)
        self.servo_combo.bind('<<ComboboxSelected>>', self.on_servo_select)
        self.servo_combo.pack(fill=tk.X, pady=5)
        
        self.angle_var = tk.DoubleVar(value=180)
        ttk.Label(control_frame, text='舵机角度:').pack(anchor=tk.W)
        self.angle_scale = ttk.Scale(control_frame, from_=0, to=360, variable=self.angle_var, command=self.on_angle_change)
        self.angle_scale.pack(fill=tk.X, pady=5)
        
        self.angle_label_var = tk.StringVar(value='180°')
        ttk.Label(control_frame, textvariable=self.angle_label_var, font=('Arial', 20)).pack(pady=10)
        
        ttk.Label(control_frame, text='预设位置:').pack(anchor=tk.W)
        preset_frame = ttk.Frame(control_frame)
        preset_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(preset_frame, text='0°', command=lambda: self.manual_set_angle(0)).pack(side=tk.LEFT, padx=2)
        ttk.Button(preset_frame, text='90°', command=lambda: self.manual_set_angle(90)).pack(side=tk.LEFT, padx=2)
        ttk.Button(preset_frame, text='180°', command=lambda: self.manual_set_angle(180)).pack(side=tk.LEFT, padx=2)
        ttk.Button(preset_frame, text='270°', command=lambda: self.manual_set_angle(270)).pack(side=tk.LEFT, padx=2)
        ttk.Button(preset_frame, text='移动', command=lambda: self.manual_set_angle(self.angle_var.get())).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(control_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        ttk.Label(control_frame, text='所有舵机:').pack(anchor=tk.W)
        all_frame = ttk.Frame(control_frame)
        all_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(all_frame, text='回到初始位置', command=self.home_position).pack(side=tk.LEFT, padx=2)
        ttk.Button(all_frame, text='读取当前位置', command=self.read_all_positions).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(control_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        button_frame = ttk.Frame(control_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Frame(button_frame).pack(side=tk.LEFT, expand=True)
        self.start_button = ttk.Button(button_frame, text='开始控制', command=self.start_control)
        self.start_button.pack(side=tk.LEFT, padx=10)
        
        self.stop_button = ttk.Button(button_frame, text='停止控制', command=self.stop_control, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=10)
        ttk.Frame(button_frame).pack(side=tk.LEFT, expand=True)
        
        help_frame = ttk.LabelFrame(main_frame, text='手柄控制说明', padding='10')
        help_frame.pack(fill=tk.X, pady=5)
        
        help_text = '''摇杆左右 → 控制当前选中舵机左右转动
方向键左/右 → 快速控制当前舵机
按钮A/B/X/Y → 预设位置 (0°/90°/180°/270°)
方向键上/下 → 切换控制的舵机'''
        ttk.Label(help_frame, text=help_text, justify=tk.LEFT).pack(anchor=tk.W)
    
    def connect_servo(self):
        port = self.port_var.get()
        if not port:
            messagebox.showerror('错误', '请输入串口路径')
            return
        
        try:
            self.servo = ST3215(port)
            self.servo_connected = True
            self.servo_status_label.config(text=f'舵机: 已连接到 {port}', fg='green')
            messagebox.showinfo('成功', f'已连接到 {port}')
        except Exception as e:
            messagebox.showerror('错误', f'连接失败: {e}')
    
    def test_all_servos(self):
        if not self.servo_connected or not self.servo:
            messagebox.showwarning('警告', '请先连接舵机')
            return
        
        results = []
        for key, config in ARM_SERVOS.items():
            try:
                result = self.servo.PingServo(config['id'])
                status = '✓' if result else '✗'
                results.append(f'{config["name"]} (ID={config["id"]}): {status}')
            except:
                results.append(f'{config["name"]} (ID={config["id"]}): ✗')
        
        result_text = '\n'.join(results)
        messagebox.showinfo('舵机测试结果', result_text)
    
    def disconnect_servo(self):
        if self.servo:
            try:
                self.servo.portHandler.closePort()
            except:
                pass
            self.servo = None
            self.servo_connected = False
            self.servo_status_label.config(text='舵机: 未连接', fg='red')
            messagebox.showinfo('成功', '已断开连接')
    
    def refresh_gamepads(self):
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
    
    def on_servo_select(self, event):
        selection = self.servo_combo.get()
        if selection:
            key = selection.split(' - ')[0]
            self.selected_servo = key
            self.angle_var.set(self.servo_angles[key])
            self.angle_label_var.set(f'{int(self.servo_angles[key])}°')
    
    def start_control(self):
        if not self.servo_connected:
            messagebox.showwarning('警告', '请先连接舵机')
            return
        
        if not self.gamepad_var.get():
            messagebox.showwarning('警告', '请先选择手柄')
            return
        
        try:
            gamepad_index = int(self.gamepad_var.get().split(' - ')[0])
            self.joystick = pygame.joystick.Joystick(gamepad_index)
            self.joystick.init()
            
            self.running = True
            self.start_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)
            self.gamepad_status_label.config(text=f'手柄: 已连接 - {self.joystick.get_name()}', fg='green')
        except Exception as e:
            messagebox.showerror('错误', f'连接手柄失败: {str(e)}')
    
    def stop_control(self):
        self.running = False
        if self.joystick:
            self.joystick.quit()
            self.joystick = None
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.gamepad_status_label.config(text='手柄: 未连接', fg='red')
    
    def on_angle_change(self, value):
        self.angle_label_var.set(f'{int(float(value))}°')
    
    def manual_set_angle(self, angle):
        if not self.servo_connected or not self.servo:
            messagebox.showwarning('警告', '请先连接舵机')
            return
        
        try:
            angle = int(angle)
            self.angle_var.set(angle)
            self.angle_label_var.set(f'{angle}°')
            self.set_servo_angle(self.selected_servo, angle)
        except Exception as e:
            messagebox.showerror('错误', f'设置角度失败: {e}')
    
    def set_servo_angle(self, servo_key, angle):
        if self.servo_connected and self.servo:
            try:
                config = ARM_SERVOS[servo_key]
                servo_id = config['id']
                angle = max(config['min'], min(config['max'], angle))
                position = int((angle / 360) * 4096)
                position = max(0, min(4095, position))
                print(f'设置 {config["name"]} (ID={servo_id}) 到 {angle}°')
                self.servo.MoveTo(servo_id, position, speed=1000)
                self.servo_angles[servo_key] = angle
            except Exception as e:
                print(f'设置舵机角度失败: {e}')
    
    def home_position(self):
        if not self.servo_connected or not self.servo:
            messagebox.showwarning('警告', '请先连接舵机')
            return
        
        print('回到初始位置...')
        for key, config in ARM_SERVOS.items():
            self.set_servo_angle(key, config['angle'])
    
    def read_all_positions(self):
        if not self.servo_connected or not self.servo:
            messagebox.showwarning('警告', '请先连接舵机')
            return
        
        positions = []
        for key, config in ARM_SERVOS.items():
            try:
                pos = self.servo.ReadPosition(config['id'])
                if pos is not None:
                    angle = (pos / 4096) * 360
                    positions.append(f'{config["name"]}: {angle:.1f}°')
                    self.servo_angles[key] = angle
                else:
                    positions.append(f'{config["name"]}: 读取失败')
            except:
                positions.append(f'{config["name"]}: 错误')
        
        result_text = '\n'.join(positions)
        messagebox.showinfo('当前位置', result_text)
    
    def update(self):
        if self.running and self.joystick:
            try:
                for event in pygame.event.get():
                    if event.type == pygame.JOYBUTTONDOWN:
                        print(f'按钮按下: {event.button}')
                        if event.button == 0:
                            self.manual_set_angle(0)
                        elif event.button == 2:
                            self.manual_set_angle(180)
                        elif event.button == 1:
                            self.manual_set_angle(90)
                        elif event.button == 3:
                            self.manual_set_angle(270)
                    
                    elif event.type == pygame.JOYHATMOTION:
                        print(f'方向键事件: {event.value}')
                        if event.value[0] == -1:
                            current = self.servo_angles[self.selected_servo]
                            self.set_servo_angle(self.selected_servo, current - 10)
                            self.angle_var.set(self.servo_angles[self.selected_servo])
                            self.angle_label_var.set(f'{int(self.servo_angles[self.selected_servo])}°')
                        elif event.value[0] == 1:
                            current = self.servo_angles[self.selected_servo]
                            self.set_servo_angle(self.selected_servo, current + 10)
                            self.angle_var.set(self.servo_angles[self.selected_servo])
                            self.angle_label_var.set(f'{int(self.servo_angles[self.selected_servo])}°')
                        elif event.value[1] == 1:
                            self.next_servo()
                        elif event.value[1] == -1:
                            self.prev_servo()
                
                axis_0_value = self.joystick.get_axis(0)
                if abs(axis_0_value) > 0.3:
                    delta = int(axis_0_value * 5)
                    current = self.servo_angles[self.selected_servo]
                    new_angle = current + delta
                    self.set_servo_angle(self.selected_servo, new_angle)
                    self.angle_var.set(self.servo_angles[self.selected_servo])
                    self.angle_label_var.set(f'{int(self.servo_angles[self.selected_servo])}°')
                    
            except Exception as e:
                print(f'更新错误: {e}')
        
        self.root.after(50, self.update)
    
    def next_servo(self):
        keys = list(ARM_SERVOS.keys())
        current_idx = keys.index(self.selected_servo)
        next_idx = (current_idx + 1) % len(keys)
        self.selected_servo = keys[next_idx]
        self.servo_combo.current(next_idx)
        self.angle_var.set(self.servo_angles[self.selected_servo])
        self.angle_label_var.set(f'{int(self.servo_angles[self.selected_servo])}°')
        print(f'切换到: {ARM_SERVOS[self.selected_servo]["name"]}')
    
    def prev_servo(self):
        keys = list(ARM_SERVOS.keys())
        current_idx = keys.index(self.selected_servo)
        prev_idx = (current_idx - 1) % len(keys)
        self.selected_servo = keys[prev_idx]
        self.servo_combo.current(prev_idx)
        self.angle_var.set(self.servo_angles[self.selected_servo])
        self.angle_label_var.set(f'{int(self.servo_angles[self.selected_servo])}°')
        print(f'切换到: {ARM_SERVOS[self.selected_servo]["name"]}')
    
    def on_closing(self):
        self.stop_control()
        if self.servo:
            try:
                self.servo.portHandler.closePort()
            except:
                pass
        pygame.quit()
        self.root.destroy()

if __name__ == '__main__':
    root = tk.Tk()
    app = GamepadArmControl(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()
