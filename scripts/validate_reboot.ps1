param([switch]$AfterLogin)
$ErrorActionPreference='Stop'
$bakaiRoot=Split-Path $PSScriptRoot -Parent
$started=(Get-Date).ToUniversalTime()
$baseline=Get-Content -LiteralPath (Join-Path $bakaiRoot 'data\reboot-baseline.json') -Raw | ConvertFrom-Json
$config=Get-Content -LiteralPath (Join-Path $bakaiRoot 'config\local.json') -Raw | ConvertFrom-Json
$boot=(Get-CimInstance Win32_OperatingSystem).LastBootUpTime.ToUniversalTime()
$previousBoot=([datetime]$baseline.last_boot).ToUniversalTime()
$rebooted=$boot -gt $previousBoot
$checks=@{reboot_detected=$rebooted;worker=$false;watchdog=$false;bridge=$false;scheduler=$false;mobile=$false;api=$false;dashboard=$false;sqlite=$false;history=$false;runtime=$false;private_files=$false;automatic_start=$false;backup_config=$false}
$errors=@()
if($rebooted){
 $deadline=(Get-Date).AddMinutes(3)
 do{
  try{
   $health=Invoke-RestMethod 'http://127.0.0.1:8765/api/health' -TimeoutSec 5
   $checks.api=$true;$checks.worker=$health.worker_status -eq 'ONLINE';$checks.watchdog=$health.watchdog.status -eq 'ONLINE'
   $page=Invoke-WebRequest 'http://127.0.0.1:8765/' -UseBasicParsing -TimeoutSec 5
   $checks.dashboard=$page.StatusCode -eq 200 -and $page.Content.Contains('Pilot Discovery')
   $mobile=Invoke-WebRequest 'http://127.0.0.1:8792/api/state' -UseBasicParsing -TimeoutSec 5
   $checks.mobile=$mobile.StatusCode -eq 200
   $componentRaw=& $config.python -c "import json;from bakai.core import health;print(json.dumps({n:health(n) for n in ('bridge','scheduler')}))"
   if($LASTEXITCODE -ne 0){throw 'Component probe failed'}
   $components=$componentRaw | ConvertFrom-Json
   foreach($name in @('bridge','scheduler')){$component=$components.$name;$checks[$name]=$component -and $component.status -eq 'ONLINE' -and ((Get-Date).ToUniversalTime()-([datetime]$component.timestamp).ToUniversalTime()).TotalSeconds -lt 60}
   $probeRaw=& $config.python (Join-Path $PSScriptRoot 'reboot_probe.py')
   if($LASTEXITCODE -ne 0){throw 'SQLite probe failed'}
   $probe=$probeRaw | ConvertFrom-Json
   $checks.sqlite=$probe.sqlite_ok;$checks.history=$probe.history_ok;$checks.runtime=$probe.independent_runtime;$checks.private_files=$probe.private_inputs_preserved
   $task=Get-ScheduledTask -TaskName 'BAKAI-Worker-01'
   $taskInfo=Get-ScheduledTaskInfo -TaskName 'BAKAI-Worker-01'
   $checks.automatic_start=$task.State -eq 'Running' -and $taskInfo.LastRunTime.ToUniversalTime() -gt $boot -and $task.Actions.Execute -eq $config.pythonw -and @($task.Triggers | Where-Object {$_.CimClass.CimClassName -eq 'MSFT_TaskBootTrigger'}).Count -gt 0 -and $task.Principal.LogonType -eq 'Password'
   $checks.backup_config=(Test-Path -LiteralPath $baseline.backup_path) -and (Test-Path -LiteralPath $config.python) -and (Test-Path -LiteralPath 'D:\Servidor\Backups\BAKAI')
   if(@($checks.Values | Where-Object {$_ -ne $true}).Count -eq 0){break}
  }catch{$errors+=($_.Exception.GetType().Name)}
  Start-Sleep -Seconds 5
 }while((Get-Date) -lt $deadline)
}
$allPassed=@($checks.Values | Where-Object {$_ -ne $true}).Count -eq 0
$state=if(-not $rebooted){'PENDING USER'}elseif($allPassed){'PASS'}elseif($checks.api -or $checks.sqlite){'PARTIAL'}else{'FAIL'}
$result=@{status=$state;checked_at=(Get-Date).ToUniversalTime().ToString('o');boot=$boot.ToString('o');checks=$checks;seconds_from_validator_start=[math]::Round(((Get-Date).ToUniversalTime()-$started).TotalSeconds,2);timing_note='Validator is triggered at login; duration is a startup proxy, not exact Windows login latency.';errors=@($errors | Select-Object -Unique);commit=$baseline.commit}
$result.before_login='PENDING: needs session-0 startup observation before owner interactive logon'
try {
 $observation=Get-Content (Join-Path $bakaiRoot 'data\boot\service-observation.json') -Raw | ConvertFrom-Json
 $ownerSid=([Security.Principal.NTAccount]::new($task.Principal.UserId)).Translate([Security.Principal.SecurityIdentifier]).Value
 $ownerLogons=@(Get-CimInstance Win32_LogonSession | Where-Object {$_.LogonType -in @(2,10) -and $_.StartTime.ToUniversalTime() -gt $boot} | Where-Object {@(Get-CimAssociatedInstance -InputObject $_ -Association Win32_LoggedOnUser -ResultClassName Win32_Account | Where-Object {$_.SID -eq $ownerSid}).Count -gt 0} | Sort-Object StartTime)
 if($ownerLogons.Count -and $observation.session_id -eq 0 -and ([datetime]$observation.timestamp).ToUniversalTime() -gt $boot -and ([datetime]$observation.timestamp).ToUniversalTime() -lt $ownerLogons[0].StartTime.ToUniversalTime()){$result.before_login='PASS: session-0 service observation precedes owner interactive logon'}
} catch {$result.before_login='PARTIAL: startup verified; interactive logon correlation unavailable'}
$result | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $bakaiRoot 'data\reboot-result.json') -Encoding utf8
$lines=@('# Resultado automático do reboot',"Status: $state",'',"Verificado: $($result.checked_at)",'')
foreach($key in $checks.Keys | Sort-Object){$lines+="$key : $($checks[$key])"}
$lines | Set-Content -LiteralPath (Join-Path $bakaiRoot 'data\REBOOT_RESULT.md') -Encoding utf8
$result | ConvertTo-Json -Depth 6
# No restart command here; this task only verifies. Keeps results after execution.
