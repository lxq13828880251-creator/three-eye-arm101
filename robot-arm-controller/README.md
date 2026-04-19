
# 三目机械手控制系统

基于 Python 的三目机械手控制系统，集成豆包 AI 图像识别和语音识别能力。

## 项目结构

```
robot-arm-controller/
├── config.py              # 配置文件
├── doubao_api.py          # 豆包 API 接口模块
├── robot_arm.py          # 机械手控制模块
├── vision.py             # 图像识别模块
├── speech.py             # 语音识别模块
├── main.py               # 主程序（图形化界面）
├── requirements.txt       # 依赖库列表
└── 启动三目机械手.bat    # Windows 启动脚本
```

## 功能特性

### 1. 机械手控制
- 多舵机独立控制（底座、肩部、肘部、手腕、夹爪）
- 预设动作（回原点、抓取、释放）
- 串口通信（基于 STS3215 舵机）

### 2. AI 功能
- **图像识别**：使用豆包 API 分析场景、识别物体
- **语音识别**：语音转文字，识别控制指令
- **指令解析**：AI 自动解析语音指令为机械手动作

### 3. 图形化界面
- 实时舵机控制滑块
- 系统日志显示
- 连接状态监控
- 一键动作按钮

## 硬件要求

- STS3215 舵机 x 5（或更多）
- USB 转串口模块
- 摄像头（可选，用于图像识别）
- 麦克风（可选，用于语音识别）
- 电脑（Windows/Linux/Mac）

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

或双击运行 `启动三目机械手.bat`（Windows）

### 2. 配置

编辑 `config.py` 文件：

```python
# 串口配置
SERIAL_PORT = 'COM3'  # Windows
# SERIAL_PORT = '/dev/ttyUSB0'  # Linux

# 舵机 ID 配置
ROBOT_ARM_SERVOS = {
    'base': 1,
    'shoulder': 2,
    'elbow': 3,
    'wrist': 4,
    'gripper': 5
}

# 豆包 API 密钥
DOUBAO_API_KEY = 'your-api-key-here'
```

### 3. 运行系统

```bash
python main.py
```

或双击 `启动三目机械手.bat`

## 使用说明

### 基础控制

1. **连接机械手**
   - 选择正确的串口
   - 点击"连接机械手"按钮
   - 等待所有舵机测试通过

2. **手动控制**
   - 拖动滑块控制单个舵机
   - 使用快捷按钮执行预设动作

### AI 功能

1. **图像识别**
   - 点击"分析场景"按钮
   - 系统会使用摄像头捕获并分析场景

2. **语音控制**
   - 点击"语音指令"按钮
   - 说出控制指令（如："向左移动"、"抓取物体"）
   - 系统自动解析并执行

## 配置说明

### 舵机配置

在 `config.py` 中定义每个舵机的 ID：

```python
ROBOT_ARM_SERVOS = {
    'base': 1,       # 底座旋转
    'shoulder': 2,   # 肩部
    'elbow': 3,      # 肘部
    'wrist': 4,      # 手腕
    'gripper': 5     # 夹爪
}
```

### 豆包 API 配置

1. 注册豆包账号并获取 API 密钥
2. 设置环境变量：
   ```bash
   set DOUBAO_API_KEY=your-api-key
   ```
   或在 `config.py` 中直接设置

## 测试步骤

建议按以下顺序逐步测试：

### 阶段 1：基础硬件测试
1. 测试串口连接
2. 逐个测试舵机连接
3. 测试舵机角度控制
4. 测试预设动作

### 阶段 2：机械手动作测试
1. 测试回原点
2. 测试抓取/释放
3. 测试组合动作

### 阶段 3：AI 功能测试
1. 测试图像识别（可选）
2. 测试语音识别（可选）
3. 测试指令解析（可选）

### 阶段 4：集成测试
1. 完整流程测试
2. 自动执行测试
3. 稳定性测试

## 故障排除

### 串口连接失败
- 检查串口是否被占用
- 确认串口号正确
- 检查驱动是否安装

### 舵机无响应
- 检查舵机 ID 是否正确
- 检查舵机电源
- 检查舵机连接线路

### AI 功能不工作
- 检查 API 密钥是否正确
- 检查网络连接
- 确认相关硬件（摄像头/麦克风）正常

## 开发说明

### 添加新动作

在 `robot_arm.py` 的 `RobotArm` 类中添加新方法：

```python
def your_custom_action(self):
    self.set_servo_angle('base', 90)
    self.set_servo_angle('shoulder', 120)
    # ... 更多动作
```

### 扩展 AI 指令

在 `doubao_api.py` 中修改 `recognize_speech` 方法的 prompt，添加新的动作类型。

## 许可证

本项目仅供学习和研究使用。

## 联系方式

如有问题或建议，欢迎反馈！
