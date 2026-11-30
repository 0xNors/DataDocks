@echo off
REM ============================================================
REM  DataDocks - start_datadocks.bat
REM  Launches the server and automatically restarts it if the
REM  Python process ever crashes. Leave this window running, or
REM  use install_startup.ps1 to have Windows run it silently in
REM  the background every time you log in.
REM ============================================================

cd /d "%~dp0"
title DataDocks Server

:loop
echo [DataDocks] Starting server...
python server.py
echo.
echo [DataDocks] Server stopped or crashed. Restarting in 3 seconds...
echo [DataDocks] Press CTRL+C twice to stop DataDocks completely.
timeout /t 3 /nobreak >nul
goto loop
