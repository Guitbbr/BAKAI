$ErrorActionPreference='Stop'
$bakaiRoot=Split-Path $PSScriptRoot -Parent
$baseline=Get-Content -LiteralPath (Join-Path $bakaiRoot 'data\reboot-baseline.json') -Raw | ConvertFrom-Json
$health=Invoke-RestMethod 'http://127.0.0.1:8765/api/health' -TimeoutSec 5
$jobs=@(Invoke-RestMethod 'http://127.0.0.1:8765/api/jobs')
$boot=(Get-CimInstance Win32_OperatingSystem).LastBootUpTime.ToUniversalTime().ToString('o')
$rebooted=[datetime]$boot -gt [datetime]$baseline.last_boot
$missing=@($baseline.job_ids | Where-Object {$_ -notin $jobs.id})
$backupConfigured=(Test-Path (Join-Path $bakaiRoot 'config\local.json')) -and (Test-Path 'D:\Servidor\Backups\BAKAI')
$passed=$rebooted -and $health.worker_status -ne 'OFFLINE' -and $health.watchdog.status -eq 'ONLINE' -and $missing.Count -eq 0 -and $backupConfigured
$report=@{status=if($passed){'PASS'}elseif(-not $rebooted){'PENDING USER'}else{'FAIL'};reboot_detected=$rebooted;current_boot=$boot;missing_jobs=$missing;backup_configured=$backupConfigured;health=$health}
$report | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $bakaiRoot 'data\reboot-result.json') -Encoding utf8
$report | ConvertTo-Json -Depth 12
# No reboot command; validation is read-only.
