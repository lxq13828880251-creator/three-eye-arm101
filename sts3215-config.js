const { SerialPort } = require('serialport');
const { ReadlineParser } = require('@serialport/parser-readline');
const readline = require('readline');

class STS3215Config {
  constructor() {
    this.port = null;
    this.parser = null;
    this.rl = readline.createInterface({
      input: process.stdin,
      output: process.stdout
    });
  }

  start() {
    console.log('STS3215 舵机配置工具');
    console.log('=====================');
    
    this.rl.question('请输入串口路径 (例如: COM3): ', async (portPath) => {
      try {
        console.log(`正在连接到 ${portPath}...`);
        await this.connectPort(portPath);
        this.showMenu();
      } catch (error) {
        console.error('连接失败:', error);
        this.rl.close();
      }
    });
  }

  async connectPort(portPath) {
    return new Promise((resolve, reject) => {
      this.port = new SerialPort({
        path: portPath,
        baudRate: 115200, // 飞特舵机默认波特率
        dataBits: 8,
        parity: 'none',
        stopBits: 1
      });

      this.parser = this.port.pipe(new ReadlineParser({ delimiter: '\n' }));

      this.port.on('open', () => {
        console.log('串口连接成功');
        resolve();
      });

      this.port.on('error', (err) => {
        console.error('串口错误:', err);
        reject(err);
      });

      this.parser.on('data', (data) => {
        console.log('收到响应:', data);
      });
    });
  }

  showMenu() {
    console.log('\n操作菜单:');
    console.log('1. 设置舵机 ID');
    console.log('2. 设置舵机角度');
    console.log('3. 退出');

    this.rl.question('请选择操作编号: ', (answer) => {
      switch (answer) {
        case '1':
          this.setId();
          break;
        case '2':
          this.setAngle();
          break;
        case '3':
          this.exit();
          break;
        default:
          console.log('无效的选择');
          this.showMenu();
      }
    });
  }

  setId() {
    this.rl.question('请输入当前舵机 ID (默认: 1): ', (currentIdAnswer) => {
      const currentId = parseInt(currentIdAnswer) || 1;
      
      this.rl.question('请输入新的舵机 ID (1-254): ', (newIdAnswer) => {
        const newId = parseInt(newIdAnswer);
        
        if (newId >= 1 && newId <= 254) {
          this.sendSetIdCommand(currentId, newId);
        } else {
          console.log('ID 必须在 1-254 之间');
          this.setId();
        }
      });
    });
  }

  setAngle() {
    this.rl.question('请输入舵机 ID (默认: 1): ', (idAnswer) => {
      const id = parseInt(idAnswer) || 1;
      
      this.rl.question('请输入角度 (0-360): ', (angleAnswer) => {
        const angle = parseFloat(angleAnswer);
        
        if (angle >= 0 && angle <= 360) {
          const position = Math.round((angle / 360) * 4096);
          this.sendSetAngleCommand(id, position);
        } else {
          console.log('角度必须在 0-360 之间');
          this.setAngle();
        }
      });
    });
  }

  sendSetIdCommand(currentId, newId) {
    // 飞特舵机设置 ID 指令格式
    // 帧头 0xFF 0xFF + ID + 长度 + 指令 + 参数 + 校验和
    const length = 3; // 指令长度
    const command = 0x03; // 设置 ID 指令
    
    const buffer = Buffer.alloc(6);
    buffer[0] = 0xFF;
    buffer[1] = 0xFF;
    buffer[2] = currentId;
    buffer[3] = length;
    buffer[4] = command;
    buffer[5] = newId;
    
    // 计算校验和
    let checksum = 0;
    for (let i = 2; i < 5; i++) {
      checksum += buffer[i];
    }
    checksum = ~checksum & 0xFF;
    
    const fullBuffer = Buffer.concat([buffer, Buffer.from([checksum])]);
    
    this.port.write(fullBuffer, (err) => {
      if (err) {
        console.error('发送指令失败:', err);
      } else {
        console.log(`正在设置舵机 ID 从 ${currentId} 到 ${newId}...`);
        setTimeout(() => {
          console.log('ID 设置完成');
          this.showMenu();
        }, 500);
      }
    });
  }

  sendSetAngleCommand(id, position) {
    // 飞特舵机设置角度指令格式
    // 帧头 0xFF 0xFF + ID + 长度 + 指令 + 位置高字节 + 位置低字节 + 校验和
    const length = 5; // 指令长度
    const command = 0x01; // 设置位置指令
    
    const positionHigh = (position >> 8) & 0xFF;
    const positionLow = position & 0xFF;
    
    const buffer = Buffer.alloc(7);
    buffer[0] = 0xFF;
    buffer[1] = 0xFF;
    buffer[2] = id;
    buffer[3] = length;
    buffer[4] = command;
    buffer[5] = positionHigh;
    buffer[6] = positionLow;
    
    // 计算校验和
    let checksum = 0;
    for (let i = 2; i < 6; i++) {
      checksum += buffer[i];
    }
    checksum = ~checksum & 0xFF;
    
    const fullBuffer = Buffer.concat([buffer, Buffer.from([checksum])]);
    
    this.port.write(fullBuffer, (err) => {
      if (err) {
        console.error('发送指令失败:', err);
      } else {
        const angle = Math.round((position / 4096) * 360);
        console.log(`正在设置舵机 ${id} 到 ${angle} 度...`);
        setTimeout(() => {
          console.log('角度设置完成');
          this.showMenu();
        }, 500);
      }
    });
  }

  exit() {
    if (this.port) {
      this.port.close(() => {
        console.log('串口已关闭');
        this.rl.close();
      });
    } else {
      this.rl.close();
    }
  }
}

// 启动工具
const configTool = new STS3215Config();
configTool.start();
