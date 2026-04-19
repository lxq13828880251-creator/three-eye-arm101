
import sys
import os
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'python-st3215'))
from st3215 import ST3215
from config import Config

class RobotArm:
    def __init__(self):
        self.servo = None
        self.connected = False
        self.servo_positions = {}
        self.custom_poses = {}
        self.recording = False
        self.recorded_frames = []
        self.saved_recordings = {}
        
        self.data_file = os.path.join(os.path.dirname(__file__), 'robot_data.json')
        
        # 每个舵机的角度范围限制
        self.servo_limits = {
            'j1': (90, 270),
            'j2': (90, 270),
            'j3': (80, 250),
            'j4': (90, 270),
            'j5': (0, 250),
            'j6': (0, 70)
        }
        
        for servo_name in Config.ROBOT_ARM_SERVOS:
            self.servo_positions[servo_name] = 180
        
        self.load_data()
    
    def connect(self):
        try:
            self.servo = ST3215(Config.SERIAL_PORT)
            self.connected = True
            print(f'机械手已连接到 {Config.SERIAL_PORT}')
            # 启动所有舵机的扭矩
            for name, servo_id in Config.ROBOT_ARM_SERVOS.items():
                try:
                    self.servo.StartServo(servo_id)
                    print(f'舵机 {name} (ID: {servo_id}) 扭矩已启用')
                except Exception as e:
                    print(f'启动舵机 {name} 扭矩失败: {e}')
            return True
        except Exception as e:
            print(f'连接机械手失败: {e}')
            return False
    
    def disconnect(self):
        if self.servo:
            try:
                self.servo.portHandler.closePort()
            except:
                pass
            self.servo = None
            self.connected = False
            print('机械手已断开连接')
    
    def test_servo(self, servo_id):
        if not self.connected or not self.servo:
            return False
        try:
            return self.servo.PingServo(servo_id)
        except Exception as e:
            print(f'测试舵机 {servo_id} 失败: {e}')
            return False
    
    def test_all_servos(self):
        print('测试所有舵机...')
        results = {}
        for name, servo_id in Config.ROBOT_ARM_SERVOS.items():
            results[name] = self.test_servo(servo_id)
            status = '✓' if results[name] else '✗'
            print(f'  {name} (ID={servo_id}): {status}')
        return results
    
    def set_servo_angle(self, servo_name, angle, speed=2400, acc=50):
        if not self.connected or not self.servo:
            print('机械手未连接')
            return False
        
        servo_id = Config.get_servo_id(servo_name)
        position = int((angle / 360) * 4096)
        position = max(0, min(4095, position))
        
        try:
            print(f'设置 {servo_name} (ID: {servo_id}) 到角度 {angle}° (位置: {position})')
            self.servo.MoveTo(servo_id, position, speed, acc)
            self.servo_positions[servo_name] = angle
            return True
        except Exception as e:
            print(f'设置舵机角度失败: {e}')
            return False
    
    def get_servo_angle(self, servo_name):
        return self.servo_positions.get(servo_name, 180)
    
    def read_servo_position(self, servo_id):
        """读取舵机的当前位置"""
        if not self.connected or not self.servo:
            return None
        try:
            position = self.servo.ReadPosition(servo_id)
            if position is not None:
                angle = (position / 4096) * 360
                return angle
            return None
        except Exception as e:
            print(f'读取舵机 {servo_id} 位置失败: {e}')
            return None
    
    def read_all_positions(self):
        """读取所有舵机的当前位置"""
        print('读取所有舵机位置...')
        positions = {}
        for name, servo_id in Config.ROBOT_ARM_SERVOS.items():
            angle = self.read_servo_position(servo_id)
            if angle is not None:
                positions[name] = round(angle, 1)
                print(f'  {name} (ID={servo_id}): {positions[name]}°')
            else:
                print(f'  {name} (ID={servo_id}): 读取失败')
        return positions
    
    def home_position(self):
        print('机械手回到初始位置')
        self.set_servo_angle('j1', 180)
        self.set_servo_angle('j2', 90)
        self.set_servo_angle('j3', 90)
        self.set_servo_angle('j4', 180)
        self.set_servo_angle('j5', 90)
        self.set_servo_angle('j6', 35)
    
    def set_all_angles(self, j1_angle, j2_angle, j3_angle, j4_angle, j5_angle, j6_angle):
        print(f'设置所有舵机角度 - j1={j1_angle}°, j2={j2_angle}°, j3={j3_angle}°, j4={j4_angle}°, j5={j5_angle}°, j6={j6_angle}°')
        self.set_servo_angle('j1', j1_angle)
        self.set_servo_angle('j2', j2_angle)
        self.set_servo_angle('j3', j3_angle)
        self.set_servo_angle('j4', j4_angle)
        self.set_servo_angle('j5', j5_angle)
        self.set_servo_angle('j6', j6_angle)
    
    def read_all_positions(self):
        print('读取所有舵机当前位置...')
        positions = {}
        for name, servo_id in Config.ROBOT_ARM_SERVOS.items():
            try:
                pos = self.servo.ReadPosition(servo_id)
                if pos is not None:
                    angle = (pos / 4096) * 360
                    positions[name] = round(angle, 1)
                    print(f'  {name} (ID={servo_id}): 位置={pos}, 角度={angle:.1f}°')
                else:
                    print(f'  {name} (ID={servo_id}): 读取失败')
            except Exception as e:
                print(f'  {name} (ID={servo_id}): 错误 - {e}')
        return positions
    
    def set_pose(self, pose_name):
        """设置机械臂到预设姿势"""
        poses = {
            'home': {
                'name': '归零',
                'j1': 180, 'j2': 180, 'j3': 180, 'j4': 180, 'j5': 180, 'j6': 35
            },
            'rest': {
                'name': '休息',
                'j1': 179, 'j2': 74, 'j3': 269, 'j4': 78, 'j5': 179, 'j6': 35
            },
            'ready': {
                'name': '准备',
                'j1': 180, 'j2': 158, 'j3': 158, 'j4': 180, 'j5': 180, 'j6': 35
            },
            'grasp': {
                'name': '抓取',
                'j1': 180, 'j2': 141, 'j3': 123, 'j4': 158, 'j5': 180, 'j6': 10
            },
            'lift': {
                'name': '抬起',
                'j1': 180, 'j2': 123, 'j3': 106, 'j4': 141, 'j5': 180, 'j6': 35
            },
            'wave': {
                'name': '挥手',
                'j1': 202, 'j2': 158, 'j3': 158, 'j4': 180, 'j5': 180, 'j6': 35
            },
            'place': {
                'name': '放置',
                'j1': 149, 'j2': 141, 'j3': 132, 'j4': 167, 'j5': 180, 'j6': 60
            },
            'look': {
                'name': '环视',
                'j1': 149, 'j2': 167, 'j3': 167, 'j4': 180, 'j5': 180, 'j6': 35
            },
            'salute': {
                'name': '敬礼',
                'j1': 180, 'j2': 149, 'j3': 202, 'j4': 141, 'j5': 180, 'j6': 35
            },
            'high5': {
                'name': '击掌',
                'j1': 202, 'j2': 132, 'j3': 123, 'j4': 158, 'j5': 180, 'j6': 35
            },
            'sleep': {
                'name': '睡眠',
                'j1': 180, 'j2': 106, 'j3': 123, 'j4': 141, 'j5': 180, 'j6': 35
            },
            'carry': {
                'name': '搬运',
                'j1': 180, 'j2': 141, 'j3': 149, 'j4': 180, 'j5': 180, 'j6': 35
            }
        }
        
        if pose_name not in poses:
            print(f'未知姿势: {pose_name}')
            return False
        
        pose = poses[pose_name]
        print(f'设置姿势: {pose["name"]}')
        
        for key, angle in pose.items():
            if key.startswith('j'):
                self.set_servo_angle(key, angle)
        
        return True
    
    def pose_home(self):
        """回原点 - 所有舵机回到初始位置"""
        return self.set_pose('home')
    
    def pose_ready(self):
        """准备姿势 - 准备好工作的姿势"""
        return self.set_pose('ready')
    
    def pose_rest(self):
        """休息姿势 - 折叠放松的姿势"""
        return self.set_pose('rest')
    
    def pose_grasp(self):
        """抓取 - 伸手抓取"""
        return self.set_pose('grasp')
    
    def pose_lift(self):
        """抬起姿势 - 抓取后抬起"""
        return self.set_pose('lift')
    
    def pose_wave(self):
        """挥手姿势"""
        return self.set_pose('wave')
    
    def pose_place(self):
        """放置姿势"""
        return self.set_pose('place')
    
    def pose_look(self):
        """环视姿势"""
        return self.set_pose('look')
    
    def pose_salute(self):
        """敬礼姿势"""
        return self.set_pose('salute')
    
    def pose_high5(self):
        """击掌姿势"""
        return self.set_pose('high5')
    
    def pose_sleep(self):
        """睡眠姿势"""
        return self.set_pose('sleep')
    
    def pose_carry(self):
        """搬运姿势"""
        return self.set_pose('carry')
    
    def auto_grasp(self, wait_time=1.0):
        """自动化抓取流程"""
        import time
        
        print('=== 开始自动化抓取流程 ===')
        
        # 步骤1: 归零
        print('步骤1: 归零')
        self.pose_home()
        time.sleep(wait_time)
        
        # 步骤2: 准备姿势
        print('步骤2: 准备')
        self.pose_ready()
        time.sleep(wait_time)
        
        # 步骤3: 抓取姿势（夹爪打开）
        print('步骤3: 抓取位置')
        self.pose_grasp()
        time.sleep(wait_time)
        
        # 步骤4: 闭合夹爪
        print('步骤4: 闭合夹爪')
        self.set_servo_angle('j6', 240)
        time.sleep(wait_time)
        
        # 步骤5: 抬起
        print('步骤5: 抬起')
        self.pose_lift()
        time.sleep(wait_time)
        
        print('=== 自动化抓取完成 ===')
        return True
    
    def auto_release(self, wait_time=1.0):
        """自动化释放流程"""
        import time
        
        print('=== 开始自动化释放流程 ===')
        
        # 步骤1: 放置姿势
        print('步骤1: 放置位置')
        self.pose_place()
        time.sleep(wait_time)
        
        # 步骤2: 打开夹爪
        print('步骤2: 释放')
        self.set_servo_angle('j6', 160)
        time.sleep(wait_time)
        
        # 步骤3: 抬起
        print('步骤3: 抬起')
        self.pose_lift()
        time.sleep(wait_time)
        
        # 步骤4: 归零
        print('步骤4: 归零')
        self.pose_home()
        time.sleep(wait_time)
        
        print('=== 自动化释放完成 ===')
        return True
    
    def save_custom_pose(self, pose_name):
        """保存当前所有舵机位置为自定义姿势"""
        if not self.connected or not self.servo:
            print('机械手未连接')
            return None
        
        print(f'保存自定义姿势: {pose_name}')
        pose_data = {}
        for name, servo_id in Config.ROBOT_ARM_SERVOS.items():
            position = self.servo.ReadPosition(servo_id)
            if position is not None:
                angle = (position / 4096) * 360
                pose_data[name] = round(angle, 1)
                print(f'  {name} (ID={servo_id}): {pose_data[name]}° (pos={position})')
        
        self.custom_poses[pose_name] = pose_data
        self.save_data()
        print(f'自定义姿势 {pose_name} 已保存')
        return pose_data
    
    def apply_custom_pose(self, pose_name):
        """应用保存的自定义姿势"""
        if pose_name not in self.custom_poses:
            print(f'自定义姿势 {pose_name} 不存在')
            return False
        
        pose_data = self.custom_poses[pose_name]
        print(f'应用自定义姿势: {pose_name}')
        
        for name, angle in pose_data.items():
            self.set_servo_angle(name, angle)
        
        return True
    
    def start_recording(self):
        """开始录制动作"""
        self.recording = True
        self.recorded_frames = []
        print('开始录制动作...')
        return True
    
    def record_frame(self):
        """录制当前帧"""
        if not self.recording or not self.connected:
            return False
        
        frame_data = {}
        for name, servo_id in Config.ROBOT_ARM_SERVOS.items():
            position = self.servo.ReadPosition(servo_id)
            if position is not None:
                angle = (position / 4096) * 360
                frame_data[name] = round(angle, 1)
        
        self.recorded_frames.append(frame_data)
        print(f'录制帧 #{len(self.recorded_frames)}')
        return True
    
    def stop_recording(self):
        """停止录制"""
        self.recording = False
        print(f'停止录制，共录制 {len(self.recorded_frames)} 帧')
        return self.recorded_frames
    
    def play_recording(self, frames, frame_delay=0.8):
        """播放录制的动作"""
        if not self.connected:
            print('机械手未连接')
            return False
        
        print(f'开始播放，共 {len(frames)} 帧')
        import time
        
        for i, frame in enumerate(frames):
            print(f'播放帧 #{i+1}/{len(frames)}')
            for name, angle in frame.items():
                self.set_servo_angle(name, angle)
            time.sleep(frame_delay)
        
        print('播放完成！')
        return True
    
    def save_recording_to_pose(self, slot):
        """把录制的第一帧保存为姿势"""
        if len(self.recorded_frames) == 0:
            print('没有录制数据')
            return None
        
        first_frame = self.recorded_frames[0]
        self.custom_poses[slot] = first_frame
        self.save_data()
        print(f'已将录制的第一帧保存到姿势 {slot}')
        return first_frame
    
    def save_recording(self, name):
        """保存录制的动作"""
        if len(self.recorded_frames) == 0:
            print('没有录制数据')
            return False
        
        self.saved_recordings[name] = self.recorded_frames.copy()
        self.save_data()
        print(f'已保存录制: {name}')
        return True
    
    def load_recording(self, name):
        """加载保存的录制"""
        if name not in self.saved_recordings:
            print(f'录制 {name} 不存在')
            return None
        
        self.recorded_frames = self.saved_recordings[name].copy()
        print(f'已加载录制: {name}')
        return self.recorded_frames
    
    def get_saved_recordings(self):
        """获取所有保存的录制名称"""
        return list(self.saved_recordings.keys())
    
    def delete_recording(self, name):
        """删除保存的录制"""
        if name in self.saved_recordings:
            del self.saved_recordings[name]
            self.save_data()
            print(f'已删除录制: {name}')
            return True
        return False
    
    def save_data(self):
        """保存所有数据到文件"""
        data = {
            'custom_poses': self.custom_poses,
            'saved_recordings': self.saved_recordings,
            'gamepad_config': getattr(self, 'gamepad_config', self.get_default_gamepad_config())
        }
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f'数据已保存到 {self.data_file}')
            return True
        except Exception as e:
            print(f'保存数据失败: {e}')
            return False
    
    def load_data(self):
        """从文件加载数据"""
        if not os.path.exists(self.data_file):
            print('数据文件不存在，使用默认值')
            return False
        
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.custom_poses = data.get('custom_poses', {})
            self.saved_recordings = data.get('saved_recordings', {})
            self.gamepad_config = data.get('gamepad_config', self.get_default_gamepad_config())
            
            print(f'数据已从 {self.data_file} 加载')
            print(f'  - 自定义姿势: {list(self.custom_poses.keys())}')
            print(f'  - 保存的录制: {list(self.saved_recordings.keys())}')
            return True
        except Exception as e:
            print(f'加载数据失败: {e}')
            return False
    
    def get_default_gamepad_config(self):
        """获取默认的游戏手柄配置"""
        config = {}
        for servo_name in Config.ROBOT_ARM_SERVOS:
            config[servo_name] = {
                'axis': 0,
                'inverted': False,
                'enabled': True
            }
        return config
    
    def save_gamepad_config(self, config):
        """保存游戏手柄配置"""
        self.gamepad_config = config
        self.save_data()
    
    def get_gamepad_config(self):
        """获取游戏手柄配置"""
        if not hasattr(self, 'gamepad_config'):
            self.gamepad_config = self.get_default_gamepad_config()
        return self.gamepad_config
