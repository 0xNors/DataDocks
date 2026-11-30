<#
.SYNOPSIS
  Registers DataDocks to start automatically, in the background, whenever
  you log into Windows - with no console window and automatic restart if
  the process crashes.

.USAGE
  Right-click this file -> "Run with PowerShell" (or run from an elevated
  PowerShell prompt: powershell -ExecutionPolicy Bypass -File install_startup.ps1)

  To remove it later, run: powershell -ExecutionPolicy Bypass -File install_startup.ps1 -Uninstall
#>

param(
    [switch]$Uninstall
)

$TaskName    = "DataDocks"
$ProjectDir  = $PSScriptRoot
$BatchPath   = Join-Path $ProjectDir "start_datadocks.bat"

if ($Uninstall) {
    if (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue) {
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
        Write-Host "[DataDocks] Removed scheduled task '$TaskName'. It will no longer start automatically."
    } else {
        Write-Host "[DataDocks] No scheduled task named '$TaskName' was found."
    }
    return
}

if (-not (Test-Path $BatchPath)) {
    Write-Error "Could not find start_datadocks.bat next to this script. Run install_startup.ps1 from inside the DataDocks folder."
    return
}

# Runs start_datadocks.bat with no visible window, restarting the Python
# process automatically if it ever exits (see the retry loop in the .bat).
$Action  = New-ScheduledTaskAction -Execute "wscript.exe" -Argument "`"$ProjectDir\run_hidden.vbs`""
$Trigger = New-ScheduledTaskTrigger -AtLogOn
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)

Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Settings $Settings -Description "Starts the DataDocks personal cloud server at login." -Force | Out-Null

Write-Host "[DataDocks] Installed. DataDocks will now start automatically (hidden) next time you log in."
Write-Host "[DataDocks] To start it right now without logging out, run: schtasks /Run /TN `"$TaskName`""
Write-Host "[DataDocks] To remove auto-start later: powershell -ExecutionPolicy Bypass -File install_startup.ps1 -Uninstall"
