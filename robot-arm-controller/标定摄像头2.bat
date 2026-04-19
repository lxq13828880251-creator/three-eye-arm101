
@echo off
echo ============================================================
echo   Camera 2 (RIGHT) - Auto Calibration
echo ============================================================
echo.
echo 将棋盘格放在摄像头2前面
echo 程序会自动检测并采集
echo.
echo 按任意键开始...
pause
python auto_calibrate.py 2 15 90
echo.
echo 完成！按任意键退出...
pause

