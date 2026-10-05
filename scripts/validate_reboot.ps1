param([switch]$AfterLogin)
$ErrorActionPreference='Stop'
$bakaiRoot=Split-Path $PSScriptRoot -Parent
$started=(Get-Date).ToUniversalTime()
$baseline=Get-Content -LiteralPath (Join-Path $bakaiRoot 'data\reboot-baseline.json') -Raw | ConvertFrom-Json
$config=Get-Content -LiteralPath (Join-Path $bakaiRoot 'config\local.json') -Raw | ConvertFrom-Json
$boot=(Get-CimInstance Win32_OperatingSystem).LastBootUpTime.ToUniversalTime()
$previousBoot=([datetime]$baseline.last_boot).ToUniversalTime()
$rebooted=$boot -gt $previousBoot
$checks=@{reboot_detected=$rebooted;worker=$false;watchdog=$false;api=$false;dashboard=$false;sqlite=$false;history=$false;runtime=$false;private_files=$false;automatic_start=$false;backup_config=$false}
$errors=@()
if($rebooted){
 $deadline=(Get-Date).AddMinutes(3)
 do{
  try{
   $health=Invoke-RestMethod 'http://127.0.0.1:8765/api/health' -TimeoutSec 5
   $checks.api=$true;$checks.worker=$health.worker_status -eq 'ONLINE';$checks.watchdog=$health.watchdog.status -eq 'ONLINE'
   $page=Invoke-WebRequest 'http://127.0.0.1:8765/' -UseBasicParsing -TimeoutSec 5
   $checks.dashboard=$page.StatusCode -eq 200 -and $page.Content.Contains('Pilot Discovery')
   $probeRaw=& $config.python (Join-Path $PSScriptRoot 'reboot_probe.py')
   if($LASTEXITCODE -ne 0){throw 'SQLite probe failed'}
   $probe=$probeRaw | ConvertFrom-Json
   $checks.sqlite=$probe.sqlite_ok;$checks.history=$probe.history_ok;$checks.runtime=$probe.independent_runtime;$checks.private_files=$probe.private_inputs_preserved
   $task=Get-ScheduledTask -TaskName 'BAKAI-Worker-01'
   $taskInfo=Get-ScheduledTaskInfo -TaskName 'BAKAI-Worker-01'
   $checks.automatic_start=$task.State -eq 'Running' -and $taskInfo.LastRunTime.ToUniversalTime() -gt $boot -and $task.Actions.Execute -eq $config.pythonw
   $checks.backup_config=(Test-Path -LiteralPath $baseline.backup_path) -and (Test-Path -LiteralPath $config.python) -and (Test-Path -LiteralPath 'D:\Servidor\Backups\BAKAI')
   if(@($checks.Values | Where-Object {$_ -ne $true}).Count -eq 0){break}
  }catch{$errors+=($_.Exception.GetType().Name)}
  Start-Sleep -Seconds 5
 }while((Get-Date) -lt $deadline)
}
$allPassed=@($checks.Values | Where-Object {$_ -ne $true}).Count -eq 0
$state=if(-not $rebooted){'PENDING USER'}elseif($allPassed){'PASS'}elseif($checks.api -or $checks.sqlite){'PARTIAL'}else{'FAIL'}
$result=@{status=$state;checked_at=(Get-Date).ToUniversalTime().ToString('o');boot=$boot.ToString('o');checks=$checks;seconds_from_validator_start=[math]::Round(((Get-Date).ToUniversalTime()-$started).TotalSeconds,2);timing_note='Validator is triggered at login; duration is a startup proxy, not exact Windows login latency.';errors=@($errors | Select-Object -Unique);commit=$baseline.commit}
$result | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $bakaiRoot 'data\reboot-result.json') -Encoding utf8
$lines=@('# Resultado automático do reboot',"Status: $state",'',"Verificado: $($result.checked_at)",'')
foreach($key in $checks.Keys | Sort-Object){$lines+="$key : $($checks[$key])"}
$lines | Set-Content -LiteralPath (Join-Path $bakaiRoot 'data\REBOOT_RESULT.md') -Encoding utf8
$result | ConvertTo-Json -Depth 6
# No restart command here; this task only verifies. Keeps results after execution.
