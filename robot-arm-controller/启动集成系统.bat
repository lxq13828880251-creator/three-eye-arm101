
@echo off
cd /d "%~dp0"
echo ========================================
echo   三目机械手集成控制系统
echo ========================================
echo.
echo 正在检查依赖库...
pip install opencv-python Pillow
echo.
echo 正在启动集成系统...
python main-integrated.py
pause
