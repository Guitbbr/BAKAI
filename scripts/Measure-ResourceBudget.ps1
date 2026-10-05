$ErrorActionPreference='Stop'
$bakaiRoot=Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $bakaiRoot
$config=Get-Content 'config\local.json' -Raw | ConvertFrom-Json
& .\scripts\stop_bakai.ps1 | Out-Null
try{
 $baselineRaw=& $config.python -c 'import json;from bakai.host import metrics;print(json.dumps(metrics(15)))'
 $baseline=$baselineRaw | ConvertFrom-Json
 & .\scripts\start_bakai.ps1 | Out-Null
 Start-Sleep -Seconds 8
 $health=Invoke-RestMethod 'http://127.0.0.1:8765/api/health' -TimeoutSec 5
 $bakaiIds=@($health.watchdog.pid,$health.watchdog.children.worker,$health.watchdog.children.server)
 $before=Get-Process -Id $bakaiIds
 $cpuBefore=($before | Measure-Object CPU -Sum).Sum
 $started=Get-Date
 $withRaw=& $config.python -c 'import json;from bakai.host import metrics;print(json.dumps(metrics(15)))'
 $elapsed=((Get-Date)-$started).TotalSeconds
 $after=Get-Process -Id $bakaiIds
 $cpuAfter=($after|Measure-Object CPU -Sum).Sum
 $cores=(Get-CimInstance Win32_ComputerSystem).NumberOfLogicalProcessors
 $ram=($after|Measure-Object WorkingSet64 -Sum).Sum
 $with=$withRaw | ConvertFrom-Json
 $report=@{baseline_system_cpu=$baseline.cpu_percent;with_bakai_system_cpu=$with.cpu_percent;system_difference=($with.cpu_percent-$baseline.cpu_percent);bakai_process_cpu_percent=[math]::Round(100*($cpuAfter-$cpuBefore)/$elapsed/$cores,3);bakai_ram_mb=[math]::Round($ram/1MB,2);process_ids=$bakaiIds;sample_seconds=$elapsed;ram_target_mb=250;cpu_target_percent=5;note='CPU attributed to BAKAI uses process CPU deltas divided by logical cores. Whole-system difference has uncontrolled desktop activity.'}
 $report | ConvertTo-Json -Depth 4 | Set-Content 'data\resource-budget.json' -Encoding utf8
 $report | ConvertTo-Json -Depth 4
}finally{& .\scripts\start_bakai.ps1 | Out-Null}
