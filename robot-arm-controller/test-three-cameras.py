
import cv2
import time

def list_and_test_cameras():
    """列出并测试所有可用的摄像头"""
    print('=' * 50)
    print('🎥 三目摄像头测试工具')
    print('=' * 50)
    print('\n正在扫描摄像头...')
    available_cameras = []
    
    for i in range(10):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                available_cameras.append(i)
                print(f'✅ 摄像头 {i} - 正常')
            else:
                print(f'⚠️  摄像头 {i} - 已连接但无法读取')
            cap.release()
    
    print(f'\n📋 找到 {len(available_cameras)} 个可用摄像头: {available_cameras}')
    return available_cameras

def show_three_cameras(camera_indices=[0, 1, 2]):
    """同时显示三个摄像头"""
    caps = []
    
    for idx in camera_indices:
        cap = cv2.VideoCapture(idx)
        if cap.isOpened():
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            caps.append((idx, cap))
            print(f'✅ 摄像头 {idx} 已启动')
        else:
            print(f'❌ 摄像头 {idx} 无法打开')
    
    if len(caps) == 0:
        print('❌ 没有摄像头可用！')
        return
    
    print('\n🎬 开始显示... 按 ESC 退出')
    
    while True:
        frames = []
        for idx, cap in caps:
            ret, frame = cap.read()
            if ret:
                # 添加标签
                cv2.putText(frame, f'Camera {idx}', (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                frames.append(frame)
        
        if len(frames) > 0:
            # 拼接显示
            if len(frames) == 1:
                combined = frames[0]
            elif len(frames) == 2:
                combined = cv2.hconcat(frames)
            else:
                # 3个摄像头：第一排2个，第二排1个居中
                row1 = cv2.hconcat(frames[:2])
                if len(frames) > 2:
                    # 给第三个帧添加边框使其居中
                    h, w = frames[0].shape[:2]
                    padding = (row1.shape[1] - w) // 2
                    frame3 = cv2.copyMakeBorder(frames[2], 0, 0, padding, padding, 
                                                cv2.BORDER_CONSTANT, value=(0, 0, 0))
                    row2 = frame3
                    combined = cv2.vconcat([row1, row2])
                else:
                    combined = row1
            
            cv2.imshow('Three Cameras', combined)
        
        key = cv2.waitKey(1) & 0xFF
        if key == 27:  # ESC
            break
    
    # 清理
    for idx, cap in caps:
        cap.release()
    cv2.destroyAllWindows()
    print('\n✅ 测试完成！')

if __name__ == '__main__':
    cameras = list_and_test_cameras()
    
    if len(cameras) > 0:
        print('\n按回车键开始显示摄像头...')
        input()
        show_three_cameras(cameras)
    else:
        print('\n❌ 未找到摄像头，请检查连接！')

