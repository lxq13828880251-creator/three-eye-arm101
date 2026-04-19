
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'python-st3215'))
from robot_arm import RobotArm

def main():
    print('=' * 50)
    print('ARM101 机械臂测试程序')
    print('=' * 50)
    
    arm = RobotArm()
    
    print('\n步骤1: 连接机械臂...')
    if not arm.connect():
        print('连接失败，请检查串口设置')
        return
    
    print('\n步骤2: 测试所有舵机连接...')
    results = arm.test_all_servos()
    
    all_ok = all(results.values())
    if not all_ok:
        print('\n警告: 部分舵机连接失败！')
        print('请检查舵机ID和连线')
    
    print('\n步骤3: 读取当前所有舵机位置...')
    positions = arm.read_current_positions()
    
    print('\n' + '=' * 50)
    print('测试前舵机位置调整建议:')
    print('=' * 50)
    print('''
为了安全测试，请按以下步骤调整舵机位置：

1. 先给所有舵机断电
2. 手动把每个舵机转到中间位置（大约180度）
3. 重新给舵机上电
4. 再次运行此测试程序确认位置

或者，你可以使用 STS3215 配置工具：
- 逐个舵机设置到安全的中间位置
- 确认每个舵机的0度位置正确
- 然后再进行机械臂测试

安全提示：
- 首次测试时，确保机械臂周围没有障碍物
- 建议先单个舵机测试，再整体测试
- 如果舵机运动异常，立即断电
''')
    
    print('\n步骤4: 测试单个舵机运动（可选）...')
    choice = input('是否要测试j1舵机移动到180度？(y/n): ')
    
    if choice.lower() == 'y':
        print('\n移动j1舵机到180度...')
        arm.set_servo_angle('j1', 180, speed=1000)
        print('完成！')
    
    print('\n测试程序结束')
    arm.disconnect()

if __name__ == '__main__':
    main()
