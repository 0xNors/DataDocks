@echo off
REM ============================================================
REM  DataDocks - build_exe.bat  (double-click on Windows)
REM  Creates ONE file:  DataDocks.exe  (in this folder)
REM ============================================================
cd /d "%~dp0"
title Building DataDocks.exe

echo [1/3] Installing requirements...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt pyinstaller || goto :error

echo [2/3] Building DataDocks.exe (1-3 minutes)...
python -m PyInstaller --noconfirm --clean --onefile --noconsole --name DataDocks ^
  --icon datadocks.ico ^
  --add-data "templates;templates" ^
  --add-data "static;static" ^
  --collect-submodules uvicorn ^
  --collect-submodules webview ^
  --hidden-import multipart ^
  --hidden-import python_multipart ^
  app.py || goto :error

copy /y dist\DataDocks.exe DataDocks.exe >nul
rmdir /s /q build 2>nul
rmdir /s /q dist 2>nul
del DataDocks.spec 2>nul

echo [3/3] Done!  ->  %~dp0DataDocks.exe
echo Double-click DataDocks.exe to open the app.
pause
exit /b 0

:error
echo [ERROR] Build failed. Install Python 3.10+ (tick "Add to PATH") and retry.
pause
exit /b 1
