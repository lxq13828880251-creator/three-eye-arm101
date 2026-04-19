
import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'python-st3215'))
from robot_arm import RobotArm

def main():
    print('=== 读取舵机位置并设置到休息姿势 ===')
    
    arm = RobotArm()
    
    if not arm.connect():
        print('连接失败')
        return
    
    print('\\n--- 步骤1: 读取当前舵机位置 ---')
    positions = arm.read_all_positions()
    
    print('\\n--- 步骤2: 设置到休息姿势 ---')
    print('设置姿势: 休息')
    arm.pose_rest()
    
    time.sleep(1.5)
    
    print('\\n--- 步骤3: 读取设置后的位置 ---')
    positions_after = arm.read_all_positions()
    
    print('\\n=== 完成！===')
    
    arm.disconnect()

if __name__ == '__main__':
    main()

