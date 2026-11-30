@echo off
REM ============================================================
REM  DataDocks - install_shortcut.bat   (no .exe needed)
REM  Installs requirements and puts a "DataDocks" icon on your
REM  Desktop. Double-click the icon to open the app.
REM  Works with Smart App Control because it runs through the
REM  official, signed Python (pythonw.exe) instead of an unsigned .exe.
REM ============================================================
cd /d "%~dp0"
title Installing DataDocks

python -m pip install --upgrade pip
python -m pip install -r requirements.txt || goto :error

for /f "delims=" %%i in ('python -c "import sys,os;print(os.path.join(os.path.dirname(sys.executable),'pythonw.exe'))"') do set PYW=%%i

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
 "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Desktop')+'\DataDocks.lnk');" ^
 "$s.TargetPath='%PYW%'; $s.Arguments='\"%~dp0app.py\"'; $s.WorkingDirectory='%~dp0';" ^
 "$s.IconLocation='%~dp0datadocks.ico'; $s.Description='DataDocks'; $s.Save()"

echo.
echo Done! Use the "DataDocks" icon on your Desktop.
echo (Keep this DataDocks folder where it is - the icon runs from here.)
pause
exit /b 0

:error
echo [ERROR] Python 3.10+ is required (tick "Add to PATH" when installing).
pause
exit /b 1
