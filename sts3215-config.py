import serial
import time
import sys

class STS3215Config:
    def __init__(self):
        self.ser = None
    
    def start(self):
        print('STS3215 舵机配置工具')
        print('=====================')
        
        # 显示可用串口
        self.list_ports()
        
        # 输入串口路径
        port = input('请输入串口路径 (例如: COM3): ')
        
        try:
            print(f'正在连接到 {port}...')
            self.connect_port(port)
            self.show_menu()
        except Exception as e:
            print(f'连接失败: {e}')
            return
    
    def list_ports(self):
        """显示可用串口"""
        import serial.tools.list_ports
        ports = list(serial.tools.list_ports.comports())
        print('可用串口设备:')
        for i, port in enumerate(ports):
            print(f'{i+1}. {port.device} - {port.description}')
        if not ports:
            print('未找到可用串口设备')
    
    def connect_port(self, port):
        """连接到指定串口"""
        self.ser = serial.Serial(
            port=port,
            baudrate=115200,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=1
        )
        print('串口连接成功')
    
    def test_connection(self):
        """测试连接"""
        if not self.ser:
            print('请先连接串口')
            return
        
        # 测试通信 - 发送 ping 指令
        print('正在测试连接...')
        try:
            # 发送 ping 指令 (读取舵机信息)
            for id in range(1, 11):  # 测试 ID 1-10
                response = self.send_command(id, 0x00, [])  # 0x00 是读取状态指令
                if response:
                    print(f'找到舵机 ID: {id}')
                    return True
            print('未找到舵机，请检查连接')
            return False
        except Exception as e:
            print(f'测试失败: {e}')
            return False
    
    def show_menu(self):
        """显示操作菜单"""
        while True:
            print('\n操作菜单:')
            print('1. 测试连接')
            print('2. 设置舵机 ID')
            print('3. 设置舵机角度')
            print('4. 退出')
            
            choice = input('请选择操作编号: ')
            
            if choice == '1':
                self.test_connection()
            elif choice == '2':
                self.set_id()
            elif choice == '3':
                self.set_angle()
            elif choice == '4':
                self.exit()
                break
            else:
                print('无效的选择')
    
    def set_id(self):
        """设置舵机 ID"""
        current_id = int(input('请输入当前舵机 ID (默认: 1): ') or '1')
        new_id = int(input('请输入新的舵机 ID (1-254): '))
        
        if 1 <= new_id <= 254:
            self.send_set_id_command(current_id, new_id)
        else:
            print('ID 必须在 1-254 之间')
            self.set_id()
    
    def set_angle(self):
        """设置舵机角度"""
        id = int(input('请输入舵机 ID (默认: 1): ') or '1')
        angle = float(input('请输入角度 (0-360): '))
        
        if 0 <= angle <= 360:
            position = int((angle / 360) * 4096)
            self.send_set_angle_command(id, position)
        else:
            print('角度必须在 0-360 之间')
            self.set_angle()
    
    def send_command(self, id, command, params):
        """发送命令到舵机"""
        length = len(params) + 2  # 指令长度 = 参数长度 + 2
        
        # 构建数据包
        packet = bytearray()
        packet.extend([0xFF, 0xFF])  # 帧头
        packet.append(id)
        packet.append(length)
        packet.append(command)
        packet.extend(params)
        
        # 计算校验和
        checksum = sum(packet[2:-1]) if len(packet) > 2 else 0
        checksum = (~checksum) & 0xFF
        packet.append(checksum)
        
        # 发送命令
        self.ser.write(packet)
        time.sleep(0.1)
        
        # 读取响应
        response = self.ser.read(100)
        return response
    
    def send_set_id_command(self, current_id, new_id):
        """发送设置 ID 命令"""
        print(f'正在设置舵机 ID 从 {current_id} 到 {new_id}...')
        response = self.send_command(current_id, 0x03, [new_id])
        time.sleep(0.5)
        print('ID 设置完成')
    
    def send_set_angle_command(self, id, position):
        """发送设置角度命令"""
        # 位置值转换为高低字节
        position_high = (position >> 8) & 0xFF
        position_low = position & 0xFF
        
        print(f'正在设置舵机 {id} 到 {int((position / 4096) * 360)} 度...')
        response = self.send_command(id, 0x01, [position_high, position_low])
        time.sleep(0.5)
        print('角度设置完成')
    
    def exit(self):
        """退出程序"""
        if self.ser:
            self.ser.close()
            print('串口已关闭')
        print('程序已退出')

if __name__ == '__main__':
    config_tool = STS3215Config()
    config_tool.start()
