' DataDocks - run_hidden.vbs
' Launches start_datadocks.bat with its console window hidden.
' Used by the scheduled task created in install_startup.ps1 so DataDocks
' runs silently in the background instead of leaving a terminal open.

Set objShell = CreateObject("WScript.Shell")
scriptDir = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
objShell.CurrentDirectory = scriptDir
objShell.Run """" & scriptDir & "\start_datadocks.bat""", 0, False
