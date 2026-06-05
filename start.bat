@echo off
cd /d "%~dp0"
echo ============================================
echo   PCP Production Planner — starting up...
echo ============================================
echo.
echo Leave this window open while you use the planner.
echo Your browser will open automatically.
echo Close this window (or press Ctrl+C) to stop.
echo.
python app.py
echo.
echo The planner has stopped.
pause
