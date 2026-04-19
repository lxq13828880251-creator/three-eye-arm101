
import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
import time

try:
    from st3215 import ST3215
except ImportError:
    print("请先安装 st3215 模块: cd python-st3215 ; pip install -e .")
    sys.exit(1)

class STS3215GUI:
    def __init__(self, root):
        self.root = root
        self.root.title('STS3215 舵机配置工具')
        self.root.geometry('700x500')
        
        self.servo = None
        self.connected = False
        
        self.main_frame = ttk.Frame(self.root, padding='8')
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        left_frame = ttk.Frame(self.main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        right_frame = ttk.Frame(self.main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(8, 0))
        
        self.create_connection_panel(left_frame)
        self.create_test_panel(left_frame)
        self.create_id_panel(left_frame)
        self.create_angle_panel(left_frame)
        
        self.create_advanced_panel(right_frame)
        self.create_offset_panel(right_frame)
    
    def create_connection_panel(self, parent):
        port_frame = ttk.LabelFrame(parent, text='串口设置', padding='8')
        port_frame.pack(fill=tk.X, pady=4)
        
        ttk.Label(port_frame, text='串口:').grid(row=0, column=0, sticky=tk.W, pady=3)
        self.port_var = tk.StringVar(value='COM3')
        ttk.Entry(port_frame, textvariable=self.port_var, width=15).grid(row=0, column=1, sticky=tk.W, pady=3)
        
        ttk.Button(port_frame, text='连接', command=self.connect_port, width=8).grid(row=0, column=2, padx=4, pady=3)
        ttk.Button(port_frame, text='断开', command=self.disconnect_port, width=8).grid(row=0, column=3, padx=4, pady=3)
        
        self.status_var = tk.StringVar(value='未连接')
        ttk.Label(port_frame, textvariable=self.status_var).grid(row=1, column=0, columnspan=4, sticky=tk.W, pady=3)
    
    def create_test_panel(self, parent):
        test_frame = ttk.LabelFrame(parent, text='测试连接', padding='8')
        test_frame.pack(fill=tk.X, pady=4)
        
        ttk.Label(test_frame, text='舵机 ID:').grid(row=0, column=0, sticky=tk.W, pady=3)
        self.test_id_var = tk.StringVar(value='1')
        ttk.Entry(test_frame, textvariable=self.test_id_var, width=8).grid(row=0, column=1, sticky=tk.W, pady=3)
        
        ttk.Button(test_frame, text='测试', command=self.test_connection, width=8).grid(row=0, column=2, padx=4, pady=3)
        ttk.Button(test_frame, text='搜索', command=self.list_servos, width=8).grid(row=0, column=3, padx=4, pady=3)
        
        self.test_result_var = tk.StringVar(value='')
        ttk.Label(test_frame, textvariable=self.test_result_var).grid(row=1, column=0, columnspan=4, sticky=tk.W, pady=3)
    
    def create_id_panel(self, parent):
        id_frame = ttk.LabelFrame(parent, text='设置舵机 ID', padding='8')
        id_frame.pack(fill=tk.X, pady=4)
        
        ttk.Label(id_frame, text='当前 ID:').grid(row=0, column=0, sticky=tk.W, pady=3)
        self.current_id_var = tk.StringVar(value='1')
        ttk.Entry(id_frame, textvariable=self.current_id_var, width=8).grid(row=0, column=1, sticky=tk.W, pady=3)
        
        ttk.Label(id_frame, text='新 ID:').grid(row=0, column=2, sticky=tk.W, pady=3)
        self.new_id_var = tk.StringVar()
        ttk.Entry(id_frame, textvariable=self.new_id_var, width=8).grid(row=0, column=3, sticky=tk.W, pady=3)
        
        ttk.Button(id_frame, text='设置', command=self.set_id, width=8).grid(row=0, column=4, padx=4, pady=3)
    
    def create_angle_panel(self, parent):
        angle_frame = ttk.LabelFrame(parent, text='设置舵机角度', padding='8')
        angle_frame.pack(fill=tk.X, pady=4)
        
        ttk.Label(angle_frame, text='舵机 ID:').grid(row=0, column=0, sticky=tk.W, pady=3)
        self.angle_id_var = tk.StringVar(value='1')
        ttk.Entry(angle_frame, textvariable=self.angle_id_var, width=8).grid(row=0, column=1, sticky=tk.W, pady=3)
        
        ttk.Label(angle_frame, text='角度:').grid(row=0, column=2, sticky=tk.W, pady=3)
        self.angle_var = tk.StringVar()
        ttk.Entry(angle_frame, textvariable=self.angle_var, width=8).grid(row=0, column=3, sticky=tk.W, pady=3)
        
        ttk.Button(angle_frame, text='设置', command=self.set_angle, width=8).grid(row=0, column=4, padx=4, pady=3)
    
    def create_advanced_panel(self, parent):
        adv_frame = ttk.LabelFrame(parent, text='高级配置 (减少抖动)', padding='8')
        adv_frame.pack(fill=tk.X, pady=4)
        
        ttk.Label(adv_frame, text='舵机 ID:').grid(row=0, column=0, sticky=tk.W, pady=3)
        self.adv_id_var = tk.StringVar(value='1')
        ttk.Entry(adv_frame, textvariable=self.adv_id_var, width=8).grid(row=0, column=1, sticky=tk.W, pady=3)
        ttk.Button(adv_frame, text='读取当前', command=self.read_adv_settings, width=10).grid(row=0, column=2, columnspan=2, padx=3, pady=3)
        
        ttk.Label(adv_frame, text='速度:').grid(row=1, column=0, sticky=tk.W, pady=3)
        self.speed_var = tk.IntVar(value=500)
        ttk.Scale(adv_frame, from_=0, to=3400, variable=self.speed_var, length=120).grid(row=1, column=1, columnspan=2, pady=3)
        self.speed_label = ttk.Label(adv_frame, text='500', width=6)
        self.speed_label.grid(row=1, column=3, pady=3)
        ttk.Button(adv_frame, text='设置', command=self.set_speed, width=6).grid(row=1, column=4, padx=3, pady=3)
        self.speed_var.trace_add('write', lambda *args: self.speed_label.config(text=str(self.speed_var.get())))
        
        ttk.Label(adv_frame, text='加速度:').grid(row=2, column=0, sticky=tk.W, pady=3)
        self.acc_var = tk.IntVar(value=20)
        ttk.Scale(adv_frame, from_=0, to=254, variable=self.acc_var, length=120).grid(row=2, column=1, columnspan=2, pady=3)
        self.acc_label = ttk.Label(adv_frame, text='20', width=6)
        self.acc_label.grid(row=2, column=3, pady=3)
        ttk.Button(adv_frame, text='设置', command=self.set_acc, width=6).grid(row=2, column=4, padx=3, pady=3)
        self.acc_var.trace_add('write', lambda *args: self.acc_label.config(text=str(self.acc_var.get())))
        
        ttk.Label(adv_frame, text='预设方案:').grid(row=3, column=0, sticky=tk.W, pady=3)
        preset_frame = ttk.Frame(adv_frame)
        preset_frame.grid(row=3, column=1, columnspan=4, sticky=tk.W, pady=3)
        
        ttk.Button(preset_frame, text='平滑', command=lambda: self.apply_preset('smooth'), width=6).pack(side=tk.LEFT, padx=1)
        ttk.Button(preset_frame, text='快速', command=lambda: self.apply_preset('fast'), width=6).pack(side=tk.LEFT, padx=1)
        ttk.Button(preset_frame, text='稳定', command=lambda: self.apply_preset('stable'), width=6).pack(side=tk.LEFT, padx=1)
        
        ttk.Separator(adv_frame, orient=tk.HORIZONTAL).grid(row=4, column=0, columnspan=5, sticky=tk.EW, pady=8)
        
        ttk.Label(adv_frame, text='不灵敏区 (减少抖动):').grid(row=5, column=0, columnspan=5, sticky=tk.W, pady=3)
        
        ttk.Label(adv_frame, text='顺时针:').grid(row=6, column=0, sticky=tk.W, pady=3)
        self.cw_dead_var = tk.IntVar(value=1)
        ttk.Scale(adv_frame, from_=0, to=32, variable=self.cw_dead_var, length=100).grid(row=6, column=1, columnspan=2, pady=3)
        self.cw_dead_label = ttk.Label(adv_frame, text='1', width=4)
        self.cw_dead_label.grid(row=6, column=3, pady=3)
        ttk.Button(adv_frame, text='设置', command=self.set_cw_dead, width=6).grid(row=6, column=4, padx=3, pady=3)
        self.cw_dead_var.trace_add('write', lambda *args: self.cw_dead_label.config(text=str(self.cw_dead_var.get())))
        
        ttk.Label(adv_frame, text='逆时针:').grid(row=7, column=0, sticky=tk.W, pady=3)
        self.ccw_dead_var = tk.IntVar(value=1)
        ttk.Scale(adv_frame, from_=0, to=32, variable=self.ccw_dead_var, length=100).grid(row=7, column=1, columnspan=2, pady=3)
        self.ccw_dead_label = ttk.Label(adv_frame, text='1', width=4)
        self.ccw_dead_label.grid(row=7, column=3, pady=3)
        ttk.Button(adv_frame, text='设置', command=self.set_ccw_dead, width=6).grid(row=7, column=4, padx=3, pady=3)
        self.ccw_dead_var.trace_add('write', lambda *args: self.ccw_dead_label.config(text=str(self.ccw_dead_var.get())))
        
        self.adv_status_var = tk.StringVar(value='就绪')
        self.adv_status_label = ttk.Label(adv_frame, textvariable=self.adv_status_var, foreground='green')
        self.adv_status_label.grid(row=8, column=0, columnspan=5, sticky=tk.W, pady=3)
        
        ttk.Label(adv_frame, text='硬件: 拧紧螺丝,固定底座', foreground='blue').grid(row=9, column=0, columnspan=5, sticky=tk.W, pady=(2, 2))
    
    def create_offset_panel(self, parent):
        offset_frame = ttk.LabelFrame(parent, text='自定义0度偏移', padding='8')
        offset_frame.pack(fill=tk.X, pady=4)
        
        ttk.Label(offset_frame, text='舵机 ID:').grid(row=0, column=0, sticky=tk.W, pady=3)
        self.offset_id_var = tk.StringVar(value='1')
        ttk.Entry(offset_frame, textvariable=self.offset_id_var, width=8).grid(row=0, column=1, sticky=tk.W, pady=3)
        
        ttk.Button(offset_frame, text='读取', command=self.read_position, width=6).grid(row=0, column=2, padx=3, pady=3)
        ttk.Button(offset_frame, text='设为0度', command=self.set_zero_offset, width=8).grid(row=0, column=3, padx=3, pady=3)
        ttk.Button(offset_frame, text='清除', command=self.clear_offset, width=6).grid(row=0, column=4, padx=3, pady=3)
        
        self.current_pos_var = tk.StringVar(value='当前位置: --')
        ttk.Label(offset_frame, textvariable=self.current_pos_var).grid(row=1, column=0, columnspan=5, sticky=tk.W, pady=3)
        
        self.offset_info_var = tk.StringVar(value='偏移状态: 无偏移')
        ttk.Label(offset_frame, textvariable=self.offset_info_var).grid(row=2, column=0, columnspan=5, sticky=tk.W, pady=3)
    
    def connect_port(self):
        port = self.port_var.get()
        if not port:
            messagebox.showerror('错误', '请输入串口路径')
            return
        
        try:
            print(f'正在连接到 {port}...')
            self.servo = ST3215(port)
            self.connected = True
            self.status_var.set(f'已连接到 {port}')
            messagebox.showinfo('成功', f'已连接到 {port}')
        except Exception as e:
            messagebox.showerror('错误', f'连接失败: {e}')
    
    def disconnect_port(self):
        if self.servo:
            try:
                self.servo.portHandler.closePort()
            except:
                pass
            self.servo = None
            self.connected = False
            self.status_var.set('未连接')
            messagebox.showinfo('成功', '已断开连接')
    
    def test_connection(self):
        if not self.connected:
            messagebox.showerror('错误', '请先连接串口')
            return
        
        try:
            test_id = int(self.test_id_var.get())
            self.test_result_var.set('正在测试...')
            self.root.update()
            
            if self.servo.PingServo(test_id):
                self.test_result_var.set(f'找到舵机 ID: {test_id}')
                messagebox.showinfo('成功', f'找到舵机 ID: {test_id}')
            else:
                self.test_result_var.set(f'未找到舵机 ID: {test_id}')
                messagebox.showwarning('警告', f'未找到舵机 ID: {test_id}')
        except ValueError:
            messagebox.showerror('错误', '请输入有效的数字')
        except Exception as e:
            self.test_result_var.set(f'测试失败: {e}')
            messagebox.showerror('错误', f'测试失败: {e}')
    
    def list_servos(self):
        if not self.connected:
            messagebox.showerror('错误', '请先连接串口')
            return
        
        self.test_result_var.set('正在搜索所有舵机...')
        self.root.update()
        
        try:
            ids = self.servo.ListServos()
            if ids:
                self.test_result_var.set(f'找到舵机 ID: {", ".join(map(str, ids))}')
                messagebox.showinfo('成功', f'找到舵机 ID: {", ".join(map(str, ids))}')
            else:
                self.test_result_var.set('未找到任何舵机')
                messagebox.showwarning('警告', '未找到任何舵机')
        except Exception as e:
            self.test_result_var.set(f'搜索失败: {e}')
            messagebox.showerror('错误', f'搜索失败: {e}')
    
    def set_id(self):
        if not self.connected:
            messagebox.showerror('错误', '请先连接串口')
            return
        
        try:
            current_id = int(self.current_id_var.get())
            new_id = int(self.new_id_var.get())
            
            if not 0 <= new_id <= 253:
                messagebox.showerror('错误', 'ID 必须在 0-253 之间')
                return
            
            error = self.servo.ChangeId(current_id, new_id)
            if error is None:
                messagebox.showinfo('成功', f'已将舵机 ID 从 {current_id} 改为 {new_id}')
            else:
                messagebox.showerror('错误', f'设置失败: {error}')
        except ValueError:
            messagebox.showerror('错误', '请输入有效的数字')
        except Exception as e:
            messagebox.showerror('错误', f'设置失败: {e}')
    
    def set_angle(self):
        if not self.connected:
            messagebox.showerror('错误', '请先连接串口')
            return
        
        try:
            id = int(self.angle_id_var.get())
            angle = float(self.angle_var.get())
            
            if not 0 <= angle <= 360:
                messagebox.showerror('错误', '角度必须在 0-360 之间')
                return
            
            position = int((angle / 360) * 4096)
            result = self.servo.MoveTo(id, position)
            if result is not None:
                messagebox.showinfo('成功', f'已将舵机 {id} 设置为 {angle} 度')
            else:
                messagebox.showerror('错误', '设置失败')
        except ValueError:
            messagebox.showerror('错误', '请输入有效的数字')
        except Exception as e:
            messagebox.showerror('错误', f'设置失败: {e}')
    
    def read_adv_settings(self):
        if not self.connected:
            messagebox.showerror('错误', '请先连接串口')
            return
        
        try:
            id = int(self.adv_id_var.get())
            self.adv_status_var.set(f'正在读取舵机 {id}...')
            self.root.update()
            
            speed = self.servo.ReadGoalSpeed(id)
            acc = self.servo.ReadAccelaration(id)
            cw_dead = self.servo.ReadCWDead(id)
            ccw_dead = self.servo.ReadCCWDead(id)
            
            if speed is not None:
                self.speed_var.set(speed)
                if acc is not None:
                    self.acc_var.set(acc)
                if cw_dead is not None:
                    self.cw_dead_var.set(cw_dead)
                if ccw_dead is not None:
                    self.ccw_dead_var.set(ccw_dead)
                
                acc_str = str(acc) if acc is not None else 'N/A'
                cw_str = str(cw_dead) if cw_dead is not None else 'N/A'
                ccw_str = str(ccw_dead) if ccw_dead is not None else 'N/A'
                self.adv_status_var.set(f'已读取 - 速度:{speed}, 加速度:{acc_str}, 不灵敏区:{cw_str}/{ccw_str}')
                self.adv_status_label.config(foreground='green')
                messagebox.showinfo('读取成功', f'已成功读取舵机 {id} 的配置！\n\n速度: {speed}\n加速度: {acc_str}\n顺时针不灵敏区: {cw_str}\n逆时针不灵敏区: {ccw_str}')
            else:
                self.adv_status_var.set('读取失败')
                self.adv_status_label.config(foreground='red')
        except ValueError:
            messagebox.showerror('错误', '请输入有效的数字')
        except Exception as e:
            self.adv_status_var.set(f'读取失败: {e}')
            self.adv_status_label.config(foreground='red')
            messagebox.showerror('错误', f'读取失败: {e}')
    
    def set_speed(self):
        if not self.connected:
            messagebox.showerror('错误', '请先连接串口')
            return
        
        try:
            id = int(self.adv_id_var.get())
            speed = self.speed_var.get()
            
            if not 0 <= speed <= 3400:
                messagebox.showerror('错误', '速度必须在 0-3400 之间')
                return
            
            self.adv_status_var.set(f'正在设置速度为 {speed}...')
            self.root.update()
            
            result = self.servo.SetSpeed(id, speed)
            
            if result:
                time.sleep(0.1)
                verified_speed = self.servo.ReadGoalSpeed(id)
                if verified_speed is not None:
                    self.adv_status_var.set(f'✓ 速度已设置为 {speed} (验证: {verified_speed})')
                    self.adv_status_label.config(foreground='green')
                    messagebox.showinfo('设置成功', f'速度已成功设置为 {speed}！\n验证读取: {verified_speed}')
                else:
                    self.adv_status_var.set(f'✓ 速度已设置为 {speed} (验证失败)')
                    self.adv_status_label.config(foreground='green')
                    messagebox.showinfo('设置成功', f'速度已设置为 {speed}！\n(读取验证失败)')
            else:
                self.adv_status_var.set('✗ 速度设置失败')
                self.adv_status_label.config(foreground='red')
                messagebox.showerror('错误', '设置失败')
        except ValueError:
            messagebox.showerror('错误', '请输入有效的数字')
        except Exception as e:
            self.adv_status_var.set(f'✗ 设置失败: {e}')
            self.adv_status_label.config(foreground='red')
            messagebox.showerror('错误', f'设置失败: {e}')
    
    def set_acc(self):
        if not self.connected:
            messagebox.showerror('错误', '请先连接串口')
            return
        
        try:
            id = int(self.adv_id_var.get())
            acc = self.acc_var.get()
            
            if not 0 <= acc <= 254:
                messagebox.showerror('错误', '加速度必须在 0-254 之间')
                return
            
            self.adv_status_var.set(f'正在设置加速度为 {acc}...')
            self.root.update()
            
            result = self.servo.SetAcceleration(id, acc)
            
            if result:
                time.sleep(0.1)
                verified_acc = self.servo.ReadAccelaration(id)
                if verified_acc is not None:
                    self.adv_status_var.set(f'✓ 加速度已设置为 {acc} (验证: {verified_acc})')
                    self.adv_status_label.config(foreground='green')
                    messagebox.showinfo('设置成功', f'加速度已成功设置为 {acc}！\n验证读取: {verified_acc}')
                else:
                    self.adv_status_var.set(f'✓ 加速度已设置为 {acc} (验证失败)')
                    self.adv_status_label.config(foreground='green')
                    messagebox.showinfo('设置成功', f'加速度已设置为 {acc}！\n(读取验证失败)')
            else:
                self.adv_status_var.set('✗ 加速度设置失败')
                self.adv_status_label.config(foreground='red')
                messagebox.showerror('错误', '设置失败')
        except ValueError:
            messagebox.showerror('错误', '请输入有效的数字')
        except Exception as e:
            self.adv_status_var.set(f'✗ 设置失败: {e}')
            self.adv_status_label.config(foreground='red')
            messagebox.showerror('错误', f'设置失败: {e}')
    
    def apply_preset(self, preset_name):
        if not self.connected:
            messagebox.showerror('错误', '请先连接串口')
            return
        
        presets = {
            'smooth': {'speed': 800, 'acc': 30, 'cw_dead': 3, 'ccw_dead': 3, 'name': '平滑模式'},
            'fast': {'speed': 2400, 'acc': 100, 'cw_dead': 1, 'ccw_dead': 1, 'name': '快速模式'},
            'stable': {'speed': 500, 'acc': 20, 'cw_dead': 5, 'ccw_dead': 5, 'name': '稳定模式'}
        }
        
        preset = presets.get(preset_name)
        if not preset:
            return
        
        try:
            id = int(self.adv_id_var.get())
            
            self.adv_status_var.set(f'正在应用 {preset["name"]}...')
            self.root.update()
            
            self.servo.SetSpeed(id, preset['speed'])
            self.servo.SetAcceleration(id, preset['acc'])
            self.servo.SetCWDead(id, preset['cw_dead'])
            self.servo.SetCCWDead(id, preset['ccw_dead'])
            
            self.speed_var.set(preset['speed'])
            self.acc_var.set(preset['acc'])
            self.cw_dead_var.set(preset['cw_dead'])
            self.ccw_dead_var.set(preset['ccw_dead'])
            
            time.sleep(0.1)
            
            verified_speed = self.servo.ReadGoalSpeed(id)
            verified_acc = self.servo.ReadAccelaration(id)
            verified_cw = self.servo.ReadCWDead(id)
            verified_ccw = self.servo.ReadCCWDead(id)
            
            v_speed_str = str(verified_speed) if verified_speed is not None else 'N/A'
            v_acc_str = str(verified_acc) if verified_acc is not None else 'N/A'
            v_cw_str = str(verified_cw) if verified_cw is not None else 'N/A'
            v_ccw_str = str(verified_ccw) if verified_ccw is not None else 'N/A'
            
            self.adv_status_var.set(f'✓ 已应用 {preset["name"]}')
            self.adv_status_label.config(foreground='green')
            messagebox.showinfo('预设应用成功', f'{preset["name"]} 已成功应用！\n\n目标值:\n  速度: {preset["speed"]}\n  加速度: {preset["acc"]}\n  顺时针不灵敏区: {preset["cw_dead"]}\n  逆时针不灵敏区: {preset["ccw_dead"]}\n\n验证值:\n  速度: {v_speed_str}\n  加速度: {v_acc_str}\n  顺时针不灵敏区: {v_cw_str}\n  逆时针不灵敏区: {v_ccw_str}')
        except ValueError:
            messagebox.showerror('错误', '请输入有效的数字')
        except Exception as e:
            self.adv_status_var.set(f'✗ 应用失败: {e}')
            self.adv_status_label.config(foreground='red')
            messagebox.showerror('错误', f'设置失败: {e}')
    
    def set_cw_dead(self):
        if not self.connected:
            messagebox.showerror('错误', '请先连接串口')
            return
        
        try:
            id = int(self.adv_id_var.get())
            dead = self.cw_dead_var.get()
            
            if not 0 <= dead <= 32:
                messagebox.showerror('错误', '不灵敏区必须在 0-32 之间')
                return
            
            self.adv_status_var.set(f'正在设置顺时针不灵敏区为 {dead}...')
            self.root.update()
            
            result = self.servo.SetCWDead(id, dead)
            
            if result:
                time.sleep(0.1)
                verified_dead = self.servo.ReadCWDead(id)
                if verified_dead is not None:
                    self.adv_status_var.set(f'✓ 顺时针不灵敏区已设置为 {dead} (验证: {verified_dead})')
                    self.adv_status_label.config(foreground='green')
                    messagebox.showinfo('设置成功', f'顺时针不灵敏区已成功设置为 {dead}！\n验证读取: {verified_dead}')
                else:
                    self.adv_status_var.set(f'✓ 顺时针不灵敏区已设置为 {dead} (验证失败)')
                    self.adv_status_label.config(foreground='green')
                    messagebox.showinfo('设置成功', f'顺时针不灵敏区已设置为 {dead}！\n(读取验证失败)')
            else:
                self.adv_status_var.set('✗ 顺时针不灵敏区设置失败')
                self.adv_status_label.config(foreground='red')
                messagebox.showerror('错误', '设置失败')
        except ValueError:
            messagebox.showerror('错误', '请输入有效的数字')
        except Exception as e:
            self.adv_status_var.set(f'✗ 设置失败: {e}')
            self.adv_status_label.config(foreground='red')
            messagebox.showerror('错误', f'设置失败: {e}')
    
    def set_ccw_dead(self):
        if not self.connected:
            messagebox.showerror('错误', '请先连接串口')
            return
        
        try:
            id = int(self.adv_id_var.get())
            dead = self.ccw_dead_var.get()
            
            if not 0 <= dead <= 32:
                messagebox.showerror('错误', '不灵敏区必须在 0-32 之间')
                return
            
            self.adv_status_var.set(f'正在设置逆时针不灵敏区为 {dead}...')
            self.root.update()
            
            result = self.servo.SetCCWDead(id, dead)
            
            if result:
                time.sleep(0.1)
                verified_dead = self.servo.ReadCCWDead(id)
                if verified_dead is not None:
                    self.adv_status_var.set(f'✓ 逆时针不灵敏区已设置为 {dead} (验证: {verified_dead})')
                    self.adv_status_label.config(foreground='green')
                    messagebox.showinfo('设置成功', f'逆时针不灵敏区已成功设置为 {dead}！\n验证读取: {verified_dead}')
                else:
                    self.adv_status_var.set(f'✓ 逆时针不灵敏区已设置为 {dead} (验证失败)')
                    self.adv_status_label.config(foreground='green')
                    messagebox.showinfo('设置成功', f'逆时针不灵敏区已设置为 {dead}！\n(读取验证失败)')
            else:
                self.adv_status_var.set('✗ 逆时针不灵敏区设置失败')
                self.adv_status_label.config(foreground='red')
                messagebox.showerror('错误', '设置失败')
        except ValueError:
            messagebox.showerror('错误', '请输入有效的数字')
        except Exception as e:
            self.adv_status_var.set(f'✗ 设置失败: {e}')
            self.adv_status_label.config(foreground='red')
            messagebox.showerror('错误', f'设置失败: {e}')
    
    def read_position(self):
        if not self.connected:
            messagebox.showerror('错误', '请先连接串口')
            return
        
        try:
            id = int(self.offset_id_var.get())
            position = self.servo.ReadPosition(id)
            correction = self.servo.ReadCorrection(id)
            
            if position is not None:
                angle = (position / 4096) * 360
                self.current_pos_var.set(f'当前位置: {position} (约 {angle:.1f} 度)')
                
                if correction is not None:
                    corr_angle = (correction / 4096) * 360
                    self.offset_info_var.set(f'偏移状态: 硬件校正 {correction} (约 {corr_angle:.1f} 度)')
                else:
                    self.offset_info_var.set('偏移状态: 无法读取硬件校正')
            else:
                self.current_pos_var.set('当前位置: 读取失败')
                messagebox.showerror('错误', '读取位置失败')
        except ValueError:
            messagebox.showerror('错误', '请输入有效的数字')
        except Exception as e:
            messagebox.showerror('错误', f'读取失败: {e}')
    
    def set_zero_offset(self):
        if not self.connected:
            messagebox.showerror('错误', '请先连接串口')
            return
        
        try:
            id = int(self.offset_id_var.get())
            position = self.servo.ReadPosition(id)
            if position is not None:
                angle = (position / 4096) * 360
                
                confirm = messagebox.askyesno(
                    '确认',
                    f'即将将舵机 {id} 当前位置设为硬件0度\n'
                    f'当前位置: {position} (约 {angle:.1f} 度)\n\n'
                    f'这将修改舵机固件，确定继续吗？'
                )
                
                if not confirm:
                    return
                
                correction = -position
                if abs(correction) > 2047:
                    messagebox.showerror('错误', '偏移量超出最大范围 (±2047)')
                    return
                
                print(f'正在解锁EEPROM...')
                if self.servo.UnLockEprom(id) != 0:
                    messagebox.showerror('错误', '解锁EEPROM失败')
                    return
                
                print(f'正在设置位置校正: {correction}...')
                result = self.servo.CorrectPosition(id, correction)
                
                print(f'正在锁定EEPROM...')
                self.servo.LockEprom(id)
                
                if result is not None:
                    self.current_pos_var.set(f'当前位置: {position} (约 {angle:.1f} 度)')
                    self.offset_info_var.set(f'偏移状态: 硬件偏移已设置 {correction}')
                    messagebox.showinfo('成功', f'已将舵机 {id} 当前位置设为硬件0度！\n请重新上电使设置生效。')
                else:
                    messagebox.showerror('错误', '设置位置校正失败')
            else:
                messagebox.showerror('错误', '读取位置失败，无法设置偏移')
        except ValueError:
            messagebox.showerror('错误', '请输入有效的数字')
        except Exception as e:
            messagebox.showerror('错误', f'设置失败: {e}')
    
    def clear_offset(self):
        if not self.connected:
            messagebox.showerror('错误', '请先连接串口')
            return
        
        try:
            id = int(self.offset_id_var.get())
            
            confirm = messagebox.askyesno(
                '确认',
                f'即将清除舵机 {id} 的硬件0度偏移\n'
                f'这将修改舵机固件，确定继续吗？'
            )
            
            if not confirm:
                return
            
            print(f'正在解锁EEPROM...')
            if self.servo.UnLockEprom(id) != 0:
                messagebox.showerror('错误', '解锁EEPROM失败')
                return
            
            print(f'正在清除位置校正...')
            result = self.servo.CorrectPosition(id, 0)
            
            print(f'正在锁定EEPROM...')
            self.servo.LockEprom(id)
            
            if result is not None:
                self.offset_info_var.set('偏移状态: 硬件偏移已清除')
                messagebox.showinfo('成功', f'已清除舵机 {id} 的硬件0度偏移！\n请重新上电使设置生效。')
            else:
                messagebox.showerror('错误', '清除位置校正失败')
        except ValueError:
            messagebox.showerror('错误', '请输入有效的数字')
        except Exception as e:
            messagebox.showerror('错误', f'清除失败: {e}')

if __name__ == '__main__':
    root = tk.Tk()
    app = STS3215GUI(root)
    root.mainloop()

