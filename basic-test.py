import serial
import time

# 打开串口
try:
    ser = serial.Serial('COM3', 115200, timeout=0.5)
    print('串口连接成功')
except Exception as e:
    print(f'串口连接失败: {e}')
    exit()

# 发送飞特舵机命令
def send_feetech_command(id, cmd, params):
    # 飞特舵机协议格式: 0xFF 0xFF ID LEN CMD PARAMS CHECKSUM
    length = len(params) + 1  # LEN = CMD(1) + PARAMS(len)
    
    # 构建命令包
    packet = bytearray([0xFF, 0xFF, id, length, cmd])
    packet.extend(params)
    
    # 计算校验和: 所有数据字节的和取反
    checksum = sum(packet[2:])
    checksum = (~checksum) & 0xFF
    packet.append(checksum)
    
    print(f"发送命令: {packet.hex(' ')}")
    
    # 清空输入缓冲区
    ser.flushInput()
    
    # 发送命令
    ser.write(packet)
    
    # 等待响应
    time.sleep(0.1)
    
    # 读取响应
    response = ser.read(100)
    print(f"收到响应: {response.hex(' ')}")
    print(f"响应长度: {len(response)}")
    print()

# 测试读取舵机信息 (Ping 命令)
print("测试读取舵机信息 (ID 1):")
send_feetech_command(1, 0x00, [])

# 测试设置舵机角度
print("测试设置舵机角度 (ID 1, 90度):")
position = int((90 / 360) * 4096)
pos_high = (position >> 8) & 0xFF
pos_low = position & 0xFF
send_feetech_command(1, 0x01, [pos_high, pos_low])

# 测试读取舵机角度
print("测试读取舵机角度 (ID 1):")
send_feetech_command(1, 0x02, [0x2A, 0x02])

# 关闭串口
ser.close()
print("测试完成")
