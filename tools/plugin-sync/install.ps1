param([switch]$Remove, [switch]$Run)
$ErrorActionPreference = 'Stop'
$task = 'Jamlow-Codex-Plugin-Sync'
$folder = Join-Path $env:LOCALAPPDATA 'Jamlow\PluginSync'
$script = Join-Path $folder 'install.ps1'
if ($Remove) {
    Unregister-ScheduledTask -TaskName $task -Confirm:$false
    return
}
if ($Run) {
    try {
        $settings = Get-Content -Raw -Encoding UTF8 (Join-Path $folder 'settings.json') | ConvertFrom-Json
        $env:CODEX_HOME = $settings.home
        $env:PATH = "$($settings.bin);$env:PATH"
        $log = Join-Path $folder 'last-run.log'
        & $settings.python (Join-Path $folder 'sync.py') --apply *> $log
        if ($LASTEXITCODE -ne 0) { throw "See $log" }
    } catch {
        $null = (New-Object -ComObject WScript.Shell).Popup("Plugin update failed. Check $folder", 30, 'Jamlow', 48)
        exit 1
    }
    exit 0
}
$python = (Get-Command python.exe -CommandType Application).Source
$bin = Split-Path (Get-Command codex -CommandType Application | Select-Object -First 1).Source
$homeDir = if ($env:CODEX_HOME) { (Resolve-Path $env:CODEX_HOME).Path } else { Join-Path $HOME '.codex' }
& $python (Join-Path $PSScriptRoot 'sync.py')
if ($LASTEXITCODE -ne 0) { throw 'Preflight failed. Task not registered.' }
New-Item -ItemType Directory -Path $folder -Force | Out-Null
Copy-Item (Join-Path $PSScriptRoot 'sync.py') $folder -Force
Copy-Item $PSCommandPath $script -Force
@{python=$python; home=$homeDir; bin=$bin} | ConvertTo-Json | Set-Content (Join-Path $folder 'settings.json') -Encoding UTF8
$action = New-ScheduledTaskAction -Execute "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -Argument ('-NoProfile -NonInteractive -WindowStyle Hidden -File "' + $script + '" -Run') -WorkingDirectory $folder
$trigger = New-ScheduledTaskTrigger -Daily -At '09:00'
$policy = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$principal = New-ScheduledTaskPrincipal -UserId ([System.Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $task -Action $action -Trigger $trigger -Settings $policy -Principal $principal -Force | Out-Null
Start-ScheduledTask -TaskName $task
Write-Output "Registered daily at 09:00. First run started. Check $folder\last-run.log"
