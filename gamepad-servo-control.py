import pygame
import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'python-st3215'))
from st3215 import ST3215

class GamepadServoControl:
    def __init__(self, root):
        self.root = root
        self.root.title('游戏手柄控制舵机')
        self.root.geometry('700x600')
        
        self.running = False
        self.joystick = None
        self.servo = None
        self.servo_connected = False
        self.current_angle = 180
        self.target_angle = 180
        self.is_rotating = False
        self.rotation_speed = 0
        
        pygame.init()
        pygame.joystick.init()
        
        self.main_frame = ttk.Frame(self.root, padding='10')
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        self.servo_frame = ttk.LabelFrame(self.main_frame, text='舵机设置', padding='10')
        self.servo_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(self.servo_frame, text='串口:').grid(row=0, column=0, sticky=tk.W, pady=5)
        self.port_var = tk.StringVar(value='COM3')
        ttk.Entry(self.servo_frame, textvariable=self.port_var, width=20).grid(row=0, column=1, sticky=tk.W, pady=5)
        
        ttk.Button(self.servo_frame, text='连接舵机', command=self.connect_servo).grid(row=0, column=2, padx=5, pady=5)
        ttk.Button(self.servo_frame, text='断开舵机', command=self.disconnect_servo, state=tk.DISABLED).grid(row=0, column=3, padx=5, pady=5)
        
        ttk.Label(self.servo_frame, text='舵机 ID:').grid(row=1, column=0, sticky=tk.W, pady=5)
        self.servo_id_var = tk.StringVar(value='1')
        ttk.Entry(self.servo_frame, textvariable=self.servo_id_var, width=10).grid(row=1, column=1, sticky=tk.W, pady=5)
        
        ttk.Button(self.servo_frame, text='测试舵机连接', command=self.test_servo_connection).grid(row=1, column=2, padx=5, pady=5)
        
        self.gamepad_frame = ttk.LabelFrame(self.main_frame, text='游戏手柄设置', padding='10')
        self.gamepad_frame.pack(fill=tk.X, pady=5)
        
        self.gamepad_count_var = tk.StringVar(value=f'检测到手柄数量: {pygame.joystick.get_count()}')
        ttk.Label(self.gamepad_frame, textvariable=self.gamepad_count_var).pack(anchor=tk.W)
        
        self.gamepad_var = tk.StringVar()
        self.gamepad_combo = ttk.Combobox(self.gamepad_frame, textvariable=self.gamepad_var, width=40)
        self.gamepad_combo.pack(fill=tk.X, pady=5)
        
        ttk.Button(self.gamepad_frame, text='刷新手柄列表', command=self.refresh_gamepads).pack(pady=5)
        
        self.status_frame = ttk.LabelFrame(self.main_frame, text='状态', padding='10')
        self.status_frame.pack(fill=tk.X, pady=5)
        
        self.servo_status_label = tk.Label(self.status_frame, text='舵机: 未连接', font=('Arial', 12, 'bold'), fg='red', bg='#f0f0f0')
        self.servo_status_label.pack(anchor=tk.W, fill=tk.X, pady=5)
        
        self.gamepad_status_label = tk.Label(self.status_frame, text='手柄: 未连接', font=('Arial', 12, 'bold'), fg='red', bg='#f0f0f0')
        self.gamepad_status_label.pack(anchor=tk.W, fill=tk.X, pady=5)
        
        self.control_frame = ttk.LabelFrame(self.main_frame, text='控制', padding='10')
        self.control_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.angle_var = tk.DoubleVar(value=180)
        ttk.Label(self.control_frame, text='舵机角度:').pack(anchor=tk.W)
        self.angle_scale = ttk.Scale(self.control_frame, from_=0, to=360, variable=self.angle_var, command=self.on_angle_change)
        self.angle_scale.pack(fill=tk.X, pady=5)
        
        self.angle_label_var = tk.StringVar(value='180°')
        ttk.Label(self.control_frame, textvariable=self.angle_label_var, font=('Arial', 20)).pack(pady=10)
        
        ttk.Label(self.control_frame, text='手动控制:').pack(anchor=tk.W)
        self.manual_button_frame = ttk.Frame(self.control_frame)
        self.manual_button_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(self.manual_button_frame, text='0°', command=lambda: self.manual_set_angle(0)).pack(side=tk.LEFT, padx=2)
        ttk.Button(self.manual_button_frame, text='90°', command=lambda: self.manual_set_angle(90)).pack(side=tk.LEFT, padx=2)
        ttk.Button(self.manual_button_frame, text='180°', command=lambda: self.manual_set_angle(180)).pack(side=tk.LEFT, padx=2)
        ttk.Button(self.manual_button_frame, text='270°', command=lambda: self.manual_set_angle(270)).pack(side=tk.LEFT, padx=2)
        ttk.Button(self.manual_button_frame, text='移动到指定角度', command=lambda: self.manual_set_angle(self.angle_var.get())).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(self.control_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        ttk.Label(self.control_frame, text='旋转控制:').pack(anchor=tk.W)
        self.rotation_button_frame = ttk.Frame(self.control_frame)
        self.rotation_button_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(self.rotation_button_frame, text='正转 ←', command=lambda: self.start_rotation(-1000)).pack(side=tk.LEFT, padx=2)
        ttk.Button(self.rotation_button_frame, text='停止旋转', command=self.stop_rotation).pack(side=tk.LEFT, padx=2)
        ttk.Button(self.rotation_button_frame, text='→ 反转', command=lambda: self.start_rotation(1000)).pack(side=tk.LEFT, padx=2)
        
        self.rotation_status_var = tk.StringVar(value='旋转: 停止')
        self.rotation_status_label = tk.Label(self.control_frame, textvariable=self.rotation_status_var, font=('Arial', 10), fg='blue')
        self.rotation_status_label.pack(anchor=tk.W, pady=5)
        
        ttk.Separator(self.control_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        self.button_frame = ttk.Frame(self.control_frame)
        self.button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Frame(self.button_frame).pack(side=tk.LEFT, expand=True)
        self.start_button = ttk.Button(self.button_frame, text='开始控制', command=self.start_control)
        self.start_button.pack(side=tk.LEFT, padx=10)
        
        self.stop_button = ttk.Button(self.button_frame, text='停止控制', command=self.stop_control, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=10)
        ttk.Frame(self.button_frame).pack(side=tk.LEFT, expand=True)
        
        self.refresh_gamepads()
        self.update()
    
    def connect_servo(self):
        port = self.port_var.get()
        if not port:
            messagebox.showerror('错误', '请输入串口路径')
            return
        
        try:
            self.servo = ST3215(port)
            self.servo_connected = True
            self.servo_status_label.config(text=f'舵机: 已连接到 {port} - 等待测试', fg='orange')
            messagebox.showinfo('成功', f'已连接到 {port}')
        except Exception as e:
            messagebox.showerror('错误', f'连接失败: {e}')
    
    def test_servo_connection(self):
        if not self.servo_connected or not self.servo:
            messagebox.showwarning('警告', '请先连接舵机')
            return
        
        try:
            servo_id = int(self.servo_id_var.get())
            print(f'正在测试舵机 ID: {servo_id}')
            
            try:
                result = self.servo.PingServo(servo_id)
                if result:
                    self.servo_status_label.config(text=f'舵机: 连接正常 - ID {servo_id} 在线!', fg='green')
                    messagebox.showinfo('成功', f'舵机 ID {servo_id} 连接正常!')
                else:
                    self.servo_status_label.config(text=f'舵机: 未响应 - ID {servo_id}', fg='red')
                    messagebox.showwarning('警告', f'舵机 ID {servo_id} 未响应!')
            except Exception as e:
                print(f'Ping 测试失败: {e}')
                self.servo_status_label.config(text=f'舵机: 测试失败 - {str(e)}', fg='red')
                messagebox.showerror('错误', f'测试失败: {e}')
                
        except Exception as e:
            messagebox.showerror('错误', f'测试失败: {e}')
    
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
            self.set_servo_angle(angle)
            print(f'手动设置舵机角度到: {angle}°')
        except Exception as e:
            messagebox.showerror('错误', f'设置角度失败: {e}')
    
    def start_rotation(self, speed):
        if not self.servo_connected or not self.servo:
            messagebox.showwarning('警告', '请先连接舵机')
            return
        
        try:
            servo_id = int(self.servo_id_var.get())
            print(f'开始旋转 - ID: {servo_id}, 速度: {speed}')
            self.servo.Rotate(servo_id, speed)
            self.is_rotating = True
            self.rotation_speed = speed
            if speed < 0:
                self.rotation_status_var.set(f'旋转: 正转 (速度: {abs(speed)})')
            else:
                self.rotation_status_var.set(f'旋转: 反转 (速度: {speed})')
        except Exception as e:
            messagebox.showerror('错误', f'旋转失败: {e}')
            import traceback
            traceback.print_exc()
    
    def stop_rotation(self):
        if not self.servo_connected or not self.servo:
            return
        
        try:
            servo_id = int(self.servo_id_var.get())
            print(f'停止旋转 - ID: {servo_id}')
            self.servo.StopServo(servo_id)
            self.is_rotating = False
            self.rotation_speed = 0
            self.rotation_status_var.set('旋转: 停止')
        except Exception as e:
            print(f'停止旋转失败: {e}')
            import traceback
            traceback.print_exc()
    
    def set_servo_angle(self, angle):
        if self.servo_connected and self.servo:
            try:
                servo_id = int(self.servo_id_var.get())
                position = int((angle / 360) * 4096)
                position = max(0, min(4095, position))
                print(f'发送舵机命令 - ID: {servo_id}, 角度: {angle}°, 位置: {position}')
                result = self.servo.MoveTo(servo_id, position)
                print(f'舵机命令结果: {result}')
            except Exception as e:
                print(f'设置舵机角度失败: {e}')
                import traceback
                traceback.print_exc()
    
    def update(self):
        if self.running and self.joystick:
            try:
                for event in pygame.event.get():
                    if event.type == pygame.JOYBUTTONDOWN:
                        print(f'按钮按下: {event.button}')
                        if event.button == 0:
                            self.set_servo_angle(0)
                            self.angle_var.set(0)
                            self.angle_label_var.set('0°')
                        elif event.button == 2:
                            self.set_servo_angle(180)
                            self.angle_var.set(180)
                            self.angle_label_var.set('180°')
                        elif event.button == 1:
                            self.set_servo_angle(90)
                            self.angle_var.set(90)
                            self.angle_label_var.set('90°')
                        elif event.button == 3:
                            self.set_servo_angle(270)
                            self.angle_var.set(270)
                            self.angle_label_var.set('270°')
                    
                    elif event.type == pygame.JOYHATMOTION:
                        print(f'方向键事件: {event.value}')
                        if event.value[0] == -1:
                            print('方向键左 - 正转')
                            self.start_rotation(-1000)
                        elif event.value[0] == 1:
                            print('方向键右 - 反转')
                            self.start_rotation(1000)
                        elif event.value[0] == 0:
                            print('方向键回中 - 停止')
                            self.stop_rotation()
                
                axis_0_value = self.joystick.get_axis(0)
                print(f'轮询 - 轴 0 值: {axis_0_value:.4f}')
                
                if abs(axis_0_value) > 0.2:
                    if axis_0_value < 0:
                        print('摇杆向左 - 正转')
                        self.start_rotation(-1000)
                    else:
                        print('摇杆向右 - 反转')
                        self.start_rotation(1000)
                else:
                    print('摇杆回中 - 停止')
                    self.stop_rotation()
                    
            except Exception as e:
                print(f'更新错误: {e}')
                import traceback
                traceback.print_exc()
        
        self.root.after(50, self.update)
    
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
    app = GamepadServoControl(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()
