$ErrorActionPreference='Stop'
$bakaiRoot=Split-Path $PSScriptRoot -Parent
# Scope only this deployment, never arbitrary Python or personal processes.
$processes=@(Get-CimInstance Win32_Process | Where-Object {$_.CommandLine -match '-m bakai\.(worker|server|watchdog|bridge)$' -and $_.ExecutablePath -like 'C:\BAKAI\runtime\*'})
$scheduler=New-Object -ComObject Schedule.Service
$scheduler.Connect()
try{$scheduler.GetFolder('\').GetTask('BAKAI-Worker-01').Stop(0)}catch{}
foreach($p in $processes){
 $current=Get-CimInstance Win32_Process -Filter ('ProcessId='+$p.ProcessId)
 if($current -and $current.CreationDate -eq $p.CreationDate -and $current.ExecutablePath -eq $p.ExecutablePath){Stop-Process -Id $p.ProcessId -ErrorAction SilentlyContinue}
}
Write-Output 'BAKAI deployment stopped; personal processes untouched.'
