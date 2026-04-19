
@echo off
cd /d "%~dp0"
echo ========================================
echo   三目机械手控制系统
echo ========================================
echo.
echo 正在检查依赖库...
pip install -r requirements.txt
echo.
echo 正在启动控制系统...
python main.py
pause
