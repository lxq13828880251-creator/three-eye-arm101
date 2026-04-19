import serial
import time

# 打开串口
try:
    ser = serial.Serial('COM3', 1000000, timeout=1)
    print('串口连接成功')
except Exception as e:
    print(f'串口连接失败: {e}')
    exit()

# 发送命令到舵机
def send_command(id, command, params):
    length = len(params) + 1  # 长度 = 指令长度(1) + 参数长度
    
    packet = bytearray()
    packet.extend([0xFF, 0xFF])  # 帧头
    packet.append(id)           # ID
    packet.append(length)       # 长度
    packet.append(command)      # 指令
    packet.extend(params)       # 参数
    
    # 计算校验和：ID + 长度 + 指令 + 参数的和取反
    checksum = sum(packet[2:])  # 从 ID 开始计算
    checksum = (~checksum) & 0xFF
    packet.append(checksum)      # 校验和
    
    print(f"发送命令: {packet.hex(' ')}")
    ser.write(packet)
    time.sleep(0.1)
    
    response = ser.read(100)
    print(f"收到响应: {response.hex(' ')}")
    print(f"响应长度: {len(response)}")
    print()

# 测试读取舵机信息
print("测试读取舵机信息 (ID 1):")
send_command(1, 0x00, [])

# 测试设置舵机角度
print("测试设置舵机角度 (ID 1, 90度):")
position = int((90 / 360) * 4096)
position_high = (position >> 8) & 0xFF
position_low = position & 0xFF
send_command(1, 0x01, [position_high, position_low])

# 关闭串口
ser.close()
print("测试完成")
