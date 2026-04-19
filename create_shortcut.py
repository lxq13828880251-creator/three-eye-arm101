import os
import sys
from pathlib import Path

try:
    import win32com.client
except ImportError:
    print("正在安装 pywin32...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pywin32"])
    import win32com.client

def create_shortcut():
    # 获取当前脚本所在目录
    current_dir = Path(__file__).parent
    bat_file = current_dir / "启动STS3215配置工具.bat"
    icon_file = current_dir / "sts3215.ico"
    
    # 获取桌面路径
    desktop = Path.home() / "Desktop"
    shortcut_path = desktop / "STS3215配置工具.lnk"
    
    # 创建快捷方式
    shell = win32com.client.Dispatch("WScript.Shell")
    shortcut = shell.CreateShortCut(str(shortcut_path))
    shortcut.Targetpath = str(bat_file)
    shortcut.WorkingDirectory = str(current_dir)
    
    if icon_file.exists():
        shortcut.IconLocation = str(icon_file)
    
    shortcut.save()
    print(f"快捷方式已创建到: {shortcut_path}")
    return True

if __name__ == "__main__":
    try:
        create_shortcut()
        print("快捷方式创建成功！")
    except Exception as e:
        print(f"创建快捷方式失败: {e}")
        print("\n您也可以手动将 '启动STS3215配置工具.bat' 复制到桌面使用")
    input("\n按任意键退出...")
