
@echo off
cd /d "%~dp0"
echo ========================================
echo   三目摄像头查看器
echo ========================================
echo.
echo 正在检查依赖库...
pip install opencv-python Pillow
echo.
echo 正在启动摄像头查看器...
python camera-viewer.py
pause
