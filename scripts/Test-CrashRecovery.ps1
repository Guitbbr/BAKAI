$ErrorActionPreference='Stop'
$bakaiRoot=Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $bakaiRoot
$config=Get-Content 'config\local.json' -Raw | ConvertFrom-Json
$oldJobs=@(Invoke-RestMethod 'http://127.0.0.1:8765/api/jobs')
$results=@()
foreach($name in @('worker','server')){
 $readyDeadline=(Get-Date).AddSeconds(30)
 do{
  $h=Invoke-RestMethod 'http://127.0.0.1:8765/api/health'
  $targetId=$h.watchdog.children.$name
  $p=Get-CimInstance Win32_Process -Filter ('ProcessId='+$targetId)
  if($p -and $p.ExecutablePath -eq $config.pythonw -and $p.CommandLine -match ('-m bakai\.'+$name+'$')){break}
  Start-Sleep -Seconds 1
 }while((Get-Date) -lt $readyDeadline)
 if(-not $p -or $p.ExecutablePath -ne $config.pythonw -or $p.CommandLine -notmatch ('-m bakai\.'+$name+'$')){throw 'Unexpected process; refusing crash test'}
 Stop-Process -Id $targetId
 $deadline=(Get-Date).AddSeconds(35)
 $recovered=$false
 do{
  Start-Sleep -Seconds 1
  try{
   $after=Invoke-RestMethod 'http://127.0.0.1:8765/api/health' -TimeoutSec 2
   $newId=$after.watchdog.children.$name
   $recovered=$newId -ne $targetId -and $newId -gt 0 -and $after.worker_status -ne 'OFFLINE'
  }catch{}
 }while(-not $recovered -and (Get-Date) -lt $deadline)
 $results+=@{component=$name;recovered=$recovered;old_pid=$targetId;new_pid=$newId}
 if(-not $recovered){throw ('Recovery failed: '+$name)}
}
$jobs=@(Invoke-RestMethod 'http://127.0.0.1:8765/api/jobs')
$missing=@($oldJobs.id | Where-Object {$_ -notin $jobs.id})
if($missing.Count){throw 'Job history did not survive'}
@{crashes=$results;missing_jobs=$missing;history_preserved=$true} | ConvertTo-Json -Depth 6 | Set-Content 'data\failure-tests.json' -Encoding utf8
$results | ConvertTo-Json
