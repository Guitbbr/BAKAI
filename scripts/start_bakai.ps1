$ErrorActionPreference='Stop'
$bakaiRoot=Split-Path $PSScriptRoot -Parent
$config=Get-Content -LiteralPath (Join-Path $bakaiRoot 'config\local.json') -Raw | ConvertFrom-Json
if(-not(Test-Path -LiteralPath $config.pythonw)){throw 'Independent runtime missing'}
if($config.pythonw -match '\.codex|codex-runtimes'){throw 'Codex runtime rejected'}
$scheduler=New-Object -ComObject Schedule.Service
$scheduler.Connect()
try{$task=$scheduler.GetFolder('\').GetTask('BAKAI-Worker-01')}catch{$task=$null}
if($task){$task.Run($null) | Out-Null}
else{Start-Process -FilePath $config.pythonw -ArgumentList @('-m','bakai.watchdog') -WorkingDirectory $bakaiRoot -WindowStyle Hidden}
Write-Output 'BAKAI start requested. Use status_bakai.ps1 to verify.'
