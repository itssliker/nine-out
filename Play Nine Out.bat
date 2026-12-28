@echo off
title Nine Out
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (py tools\build_web.py --serve) else (python tools\build_web.py --serve)
pause
