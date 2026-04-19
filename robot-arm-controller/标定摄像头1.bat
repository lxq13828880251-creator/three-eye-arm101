
@echo off
echo ============================================================
echo   Camera 1 (CENTER) - Auto Calibration
echo ============================================================
echo.
echo 将棋盘格放在摄像头1前面
echo 程序会自动检测并采集
echo.
echo 按任意键开始...
pause
python auto_calibrate.py 1 15 90
echo.
echo 完成！按任意键退出...
pause

