
import os
import sys
import pythoncom
from win32com.shell import shell, shellcon

def create_shortcut():
    desktop = shell.SHGetFolderPath(0, shellcon.CSIDL_DESKTOP, None, 0)
    
    target_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'robot-arm-controller', 'main-integrated.py')
    working_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'robot-arm-controller')
    
    shortcut_path = os.path.join(desktop, '启动三目机械手.lnk')
    
    shell_link = pythoncom.CoCreateInstance(
        shell.CLSID_ShellLink,
        None,
        pythoncom.CLSCTX_INPROC_SERVER,
        shell.IID_IShellLink
    )
    
    shell_link.SetPath(sys.executable)
    shell_link.SetArguments(f'"{target_path}"')
    shell_link.SetWorkingDirectory(working_dir)
    shell_link.SetDescription('启动ARM101三目机械手集成控制系统')
    
    persist_file = shell_link.QueryInterface(pythoncom.IID_IPersistFile)
    persist_file.Save(shortcut_path, 0)
    
    print(f'快捷方式已创建: {shortcut_path}')
    print(f'目标: {target_path}')
    print(f'工作目录: {working_dir}')
    
    return shortcut_path

if __name__ == '__main__':
    try:
        create_shortcut()
        print('\n✓ 桌面快捷方式创建成功！')
        print('你现在可以在桌面上找到"启动三目机械手"快捷方式了！')
    except Exception as e:
        print(f'创建快捷方式失败: {e}')
        import traceback
        traceback.print_exc()
    
    input('\n按回车键退出...')
