import pygame
import tkinter as tk
from tkinter import ttk, messagebox

class GamepadTester:
    def __init__(self, root):
        self.root = root
        self.root.title('游戏手柄测试工具')
        self.root.geometry('650x550')
        
        self.running = False
        self.joystick = None
        
        pygame.init()
        pygame.joystick.init()
        
        self.main_frame = ttk.Frame(self.root, padding='10')
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        self.info_frame = ttk.LabelFrame(self.main_frame, text='手柄信息', padding='10')
        self.info_frame.pack(fill=tk.X, pady=5)
        
        self.gamepad_count_var = tk.StringVar(value=f'检测到手柄数量: {pygame.joystick.get_count()}')
        ttk.Label(self.info_frame, textvariable=self.gamepad_count_var).pack(anchor=tk.W)
        
        self.gamepad_var = tk.StringVar()
        self.gamepad_combo = ttk.Combobox(self.info_frame, textvariable=self.gamepad_var, width=40)
        self.gamepad_combo.pack(fill=tk.X, pady=5)
        
        ttk.Button(self.info_frame, text='刷新手柄列表', command=self.refresh_gamepads).pack(pady=5)
        
        self.status_frame = ttk.LabelFrame(self.main_frame, text='状态', padding='10')
        self.status_frame.pack(fill=tk.X, pady=5)
        
        self.status_var = tk.StringVar(value='未连接手柄')
        ttk.Label(self.status_frame, textvariable=self.status_var, font=('Arial', 12)).pack()
        
        self.axes_frame = ttk.LabelFrame(self.main_frame, text='摇杆和扳机', padding='10')
        self.axes_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.buttons_frame = ttk.LabelFrame(self.main_frame, text='按钮', padding='10')
        self.buttons_frame.pack(fill=tk.X, pady=5)
        
        self.control_frame = ttk.Frame(self.main_frame)
        self.control_frame.pack(fill=tk.X, pady=5)
        
        self.start_button = ttk.Button(self.control_frame, text='开始测试', command=self.start_test)
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = ttk.Button(self.control_frame, text='停止测试', command=self.stop_test, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        self.refresh_gamepads()
        self.update()
    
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
    
    def clear_display(self):
        for widget in self.axes_frame.winfo_children():
            widget.destroy()
        for widget in self.buttons_frame.winfo_children():
            widget.destroy()
    
    def start_test(self):
        if not self.gamepad_var.get():
            messagebox.showwarning('警告', '请先选择手柄')
            return
        
        self.clear_display()
        
        try:
            gamepad_index = int(self.gamepad_var.get().split(' - ')[0])
            self.joystick = pygame.joystick.Joystick(gamepad_index)
            self.joystick.init()
            
            self.running = True
            self.start_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)
            
            self.init_display()
        except Exception as e:
            messagebox.showerror('错误', f'连接手柄失败: {str(e)}')
    
    def stop_test(self):
        self.running = False
        if self.joystick:
            self.joystick.quit()
            self.joystick = None
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.status_var.set('未连接手柄')
    
    def init_display(self):
        self.status_var.set(f'已连接: {self.joystick.get_name()}')
        
        num_axes = self.joystick.get_numaxes()
        self.axes_vars = []
        self.axes_labels = []
        
        for i in range(num_axes):
            var = tk.DoubleVar(value=0.0)
            label = ttk.Label(self.axes_frame, text=f'摇杆 {i}:')
            label.grid(row=i, column=0, sticky=tk.W, pady=2)
            
            progress = ttk.Progressbar(self.axes_frame, variable=var, maximum=2.0, length=200)
            progress.grid(row=i, column=1, sticky=tk.W, pady=2)
            
            value_label = ttk.Label(self.axes_frame, text='0.00')
            value_label.grid(row=i, column=2, sticky=tk.W, padx=5)
            
            self.axes_vars.append(var)
            self.axes_labels.append(value_label)
        
        num_buttons = self.joystick.get_numbuttons()
        self.buttons_vars = []
        
        for i in range(num_buttons):
            var = tk.BooleanVar(value=False)
            label = ttk.Checkbutton(self.buttons_frame, text=f'按钮 {i}', variable=var, state=tk.DISABLED)
            label.grid(row=i//8, column=i%8, sticky=tk.W, padx=5, pady=2)
            
            self.buttons_vars.append(var)
        
        num_hats = self.joystick.get_numhats()
        self.hat_labels = []
        
        for i in range(num_hats):
            label = ttk.Label(self.buttons_frame, text=f'方向键 {i}: (0, 0)')
            label.grid(row=(num_buttons+7)//8 + i, column=0, columnspan=8, sticky=tk.W, padx=5, pady=2)
            self.hat_labels.append(label)
    
    def update(self):
        if self.running and self.joystick:
            for event in pygame.event.get():
                if event.type == pygame.JOYAXISMOTION:
                    self.update_axis(event.axis, event.value)
                elif event.type == pygame.JOYBUTTONDOWN:
                    self.update_button(event.button, True)
                elif event.type == pygame.JOYBUTTONUP:
                    self.update_button(event.button, False)
                elif event.type == pygame.JOYHATMOTION:
                    self.update_hat(event.hat, event.value)
        
        self.root.after(16, self.update)
    
    def update_axis(self, axis, value):
        if hasattr(self, 'axes_vars') and axis < len(self.axes_vars):
            self.axes_vars[axis].set(value + 1.0)
            self.axes_labels[axis].config(text=f'{value:.2f}')
    
    def update_button(self, button, pressed):
        if hasattr(self, 'buttons_vars') and button < len(self.buttons_vars):
            self.buttons_vars[button].set(pressed)
    
    def update_hat(self, hat, value):
        if hasattr(self, 'hat_labels') and hat < len(self.hat_labels):
            self.hat_labels[hat].config(text=f'方向键 {hat}: {value}')
    
    def on_closing(self):
        self.stop_test()
        pygame.quit()
        self.root.destroy()

if __name__ == '__main__':
    root = tk.Tk()
    app = GamepadTester(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()
