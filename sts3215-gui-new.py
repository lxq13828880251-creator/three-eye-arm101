import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

try:
    from st3215 import ST3215
except ImportError:
    print("请先安装 st3215 模块: cd python-st3215 ; pip install -e .")
    sys.exit(1)

class STS3215GUI:
    def __init__(self, root):
        self.root = root
        self.root.title('STS3215 舵机配置工具')
        self.root.geometry('450x500')
        
        self.servo = None
        self.connected = False
        
        self.main_frame = ttk.Frame(self.root, padding='10')
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        self.port_frame = ttk.LabelFrame(self.main_frame, text='串口设置', padding='10')
        self.port_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(self.port_frame, text='串口:').grid(row=0, column=0, sticky=tk.W, pady=5)
        self.port_var = tk.StringVar(value='COM3')
        ttk.Entry(self.port_frame, textvariable=self.port_var, width=20).grid(row=0, column=1, sticky=tk.W, pady=5)
        
        ttk.Button(self.port_frame, text='连接', command=self.connect_port).grid(row=0, column=2, padx=5, pady=5)
        ttk.Button(self.port_frame, text='断开', command=self.disconnect_port).grid(row=0, column=3, padx=5, pady=5)
        
        self.status_var = tk.StringVar(value='未连接')
        ttk.Label(self.main_frame, textvariable=self.status_var).pack(pady=5)
        
        self.test_frame = ttk.LabelFrame(self.main_frame, text='测试连接', padding='10')
        self.test_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(self.test_frame, text='舵机 ID:').grid(row=0, column=0, sticky=tk.W, pady=5)
        self.test_id_var = tk.StringVar(value='1')
        ttk.Entry(self.test_frame, textvariable=self.test_id_var, width=10).grid(row=0, column=1, sticky=tk.W, pady=5)
        
        ttk.Button(self.test_frame, text='测试连接', command=self.test_connection).grid(row=0, column=2, padx=5, pady=5)
        ttk.Button(self.test_frame, text='搜索所有舵机', command=self.list_servos).grid(row=0, column=3, padx=5, pady=5)
        
        self.test_result_var = tk.StringVar(value='')
        ttk.Label(self.test_frame, textvariable=self.test_result_var).grid(row=1, column=0, columnspan=4, sticky=tk.W, pady=5)
        
        self.id_frame = ttk.LabelFrame(self.main_frame, text='设置舵机 ID', padding='10')
        self.id_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(self.id_frame, text='当前 ID:').grid(row=0, column=0, sticky=tk.W, pady=5)
        self.current_id_var = tk.StringVar(value='1')
        ttk.Entry(self.id_frame, textvariable=self.current_id_var, width=10).grid(row=0, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(self.id_frame, text='新 ID:').grid(row=1, column=0, sticky=tk.W, pady=5)
        self.new_id_var = tk.StringVar()
        ttk.Entry(self.id_frame, textvariable=self.new_id_var, width=10).grid(row=1, column=1, sticky=tk.W, pady=5)
        
        ttk.Button(self.id_frame, text='设置 ID', command=self.set_id).grid(row=1, column=2, padx=5, pady=5)
        
        self.angle_frame = ttk.LabelFrame(self.main_frame, text='设置舵机角度', padding='10')
        self.angle_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(self.angle_frame, text='舵机 ID:').grid(row=0, column=0, sticky=tk.W, pady=5)
        self.angle_id_var = tk.StringVar(value='1')
        ttk.Entry(self.angle_frame, textvariable=self.angle_id_var, width=10).grid(row=0, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(self.angle_frame, text='角度:').grid(row=1, column=0, sticky=tk.W, pady=5)
        self.angle_var = tk.StringVar()
        ttk.Entry(self.angle_frame, textvariable=self.angle_var, width=10).grid(row=1, column=1, sticky=tk.W, pady=5)
        
        ttk.Button(self.angle_frame, text='设置角度', command=self.set_angle).grid(row=1, column=2, padx=5, pady=5)
    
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

if __name__ == '__main__':
    root = tk.Tk()
    app = STS3215GUI(root)
    root.mainloop()
