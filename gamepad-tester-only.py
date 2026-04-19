import pygame
import tkinter as tk
from tkinter import ttk

class GamepadTester:
    def __init__(self, root):
        self.root = root
        self.root.title('游戏手柄测试器')
        self.root.geometry('600x500')
        
        self.running = False
        self.joystick = None
        
        pygame.init()
        pygame.joystick.init()
        
        self.main_frame = ttk.Frame(self.root, padding='10')
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        self.gamepad_frame = ttk.LabelFrame(self.main_frame, text='游戏手柄', padding='10')
        self.gamepad_frame.pack(fill=tk.X, pady=5)
        
        self.gamepad_count_var = tk.StringVar(value=f'检测到手柄数量: {pygame.joystick.get_count()}')
        ttk.Label(self.gamepad_frame, textvariable=self.gamepad_count_var).pack(anchor=tk.W)
        
        self.gamepad_var = tk.StringVar()
        self.gamepad_combo = ttk.Combobox(self.gamepad_frame, textvariable=self.gamepad_var, width=40)
        self.gamepad_combo.pack(fill=tk.X, pady=5)
        
        self.button_frame = ttk.Frame(self.gamepad_frame)
        self.button_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(self.button_frame, text='刷新手柄列表', command=self.refresh_gamepads).pack(side=tk.LEFT, padx=5)
        ttk.Button(self.button_frame, text='开始测试', command=self.start_testing).pack(side=tk.LEFT, padx=5)
        ttk.Button(self.button_frame, text='停止测试', command=self.stop_testing, state=tk.DISABLED).pack(side=tk.LEFT, padx=5)
        
        self.status_frame = ttk.LabelFrame(self.main_frame, text='状态', padding='10')
        self.status_frame.pack(fill=tk.X, pady=5)
        
        self.gamepad_status_var = tk.StringVar(value='手柄: 未连接')
        ttk.Label(self.status_frame, textvariable=self.gamepad_status_var, font=('Arial', 12, 'bold')).pack(anchor=tk.W)
        
        self.log_frame = ttk.LabelFrame(self.main_frame, text='事件日志', padding='10')
        self.log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.log_text = tk.Text(self.log_frame, height=15, wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        self.scrollbar = ttk.Scrollbar(self.log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=self.scrollbar.set)
        
        self.refresh_gamepads()
        self.update()
    
    def log(self, message):
        self.log_text.insert(tk.END, message + '\n')
        self.log_text.see(tk.END)
        print(message)
    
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
    
    def start_testing(self):
        if not self.gamepad_var.get():
            tk.messagebox.showwarning('警告', '请先选择手柄')
            return
        
        try:
            gamepad_index = int(self.gamepad_var.get().split(' - ')[0])
            self.joystick = pygame.joystick.Joystick(gamepad_index)
            self.joystick.init()
            
            self.running = True
            self.gamepad_status_var.set(f'手柄: 已连接 - {self.joystick.get_name()}')
            
            self.log(f'='*50)
            self.log(f'开始测试手柄: {self.joystick.get_name()}')
            self.log(f'摇杆数量: {self.joystick.get_numaxes()}')
            self.log(f'按钮数量: {self.joystick.get_numbuttons()}')
            self.log(f'方向键数量: {self.joystick.get_numhats()}')
            self.log(f'='*50)
            
        except Exception as e:
            tk.messagebox.showerror('错误', f'连接手柄失败: {str(e)}')
    
    def stop_testing(self):
        self.running = False
        if self.joystick:
            self.joystick.quit()
            self.joystick = None
        self.gamepad_status_var.set('手柄: 未连接')
        self.log('测试已停止')
    
    def update(self):
        if self.running and self.joystick:
            for event in pygame.event.get():
                if event.type == pygame.JOYAXISMOTION:
                    self.log(f'[摇杆] 轴 {event.axis}, 值: {event.value:.4f}')
                
                elif event.type == pygame.JOYBUTTONDOWN:
                    self.log(f'[按钮] 按下: {event.button}')
                
                elif event.type == pygame.JOYBUTTONUP:
                    self.log(f'[按钮] 松开: {event.button}')
                
                elif event.type == pygame.JOYHATMOTION:
                    self.log(f'[方向键] 值: {event.value}')
        
        self.root.after(16, self.update)
    
    def on_closing(self):
        self.stop_testing()
        pygame.quit()
        self.root.destroy()

if __name__ == '__main__':
    root = tk.Tk()
    app = GamepadTester(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()
