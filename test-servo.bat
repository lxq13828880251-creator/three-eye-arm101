@echo off
echo 释放 COM3 端口...
taskkill /f /im python.exe 2>nul
timeout /t 2 /nobreak >nul
echo 测试与舵机的通信...
python test-servo.py
pause
