$ErrorActionPreference='Stop'
$bakaiRoot=Split-Path $PSScriptRoot -Parent
$bakaiIdentity=[Security.Principal.WindowsIdentity]::GetCurrent()
if(-not ([Security.Principal.WindowsPrincipal]::new($bakaiIdentity)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'Execute na janela Administrador ja aberta.'}
$bakaiDiagnostic=@{timestamp=(Get-Date).ToUniversalTime().ToString('o');test='existing_probe_only';events=@()}
$bakaiOperational=Get-WinEvent -ListLog 'Microsoft-Windows-TaskScheduler/Operational'
$bakaiLogWasEnabled=$bakaiOperational.IsEnabled
if(-not $bakaiLogWasEnabled){$bakaiOperational.IsEnabled=$true;$bakaiOperational.SaveChanges()}
try {
try {Start-ScheduledTask -TaskName 'BAKAI-Boot-Probe' -ErrorAction Stop;$bakaiDiagnostic.start_requested=$true} catch {$bakaiDiagnostic.start_error=$_.Exception.Message}
Start-Sleep -Seconds 8
$bakaiInfo=Get-ScheduledTaskInfo -TaskName 'BAKAI-Boot-Probe'
$bakaiDiagnostic.last_run=$bakaiInfo.LastRunTime.ToString('o')
$bakaiDiagnostic.last_result=$bakaiInfo.LastTaskResult
$bakaiDiagnostic.probe_exists=Test-Path (Join-Path $bakaiRoot 'data\boot\probe.json')
foreach($bakaiLog in @('Microsoft-Windows-TaskScheduler/Operational','System','Security')){
    try {
        $bakaiFilter=@{LogName=$bakaiLog;StartTime=(Get-Date).AddMinutes(-2)}
        if($bakaiLog -eq 'Security'){$bakaiFilter.Id=4625}
        elseif($bakaiLog -eq 'System'){$bakaiFilter.ProviderName='Microsoft-Windows-TaskScheduler'}
        $bakaiDiagnostic.events+=@(Get-WinEvent -FilterHashtable $bakaiFilter -MaxEvents 12 -ErrorAction Stop | Select-Object TimeCreated,Id,ProviderName,Message)
    } catch {$bakaiDiagnostic[('log_'+$bakaiLog)]=$_.Exception.Message}
}
} finally {
    if(-not $bakaiLogWasEnabled){$bakaiOperational.IsEnabled=$false;$bakaiOperational.SaveChanges()}
}
$bakaiDiagnostic | ConvertTo-Json -Depth 5 | Set-Content (Join-Path $bakaiRoot 'data\boot\run-diagnostic.json') -Encoding utf8
Write-Host 'Diagnostico salvo. Nenhuma senha solicitada; tarefa principal nao alterada; nao reinicie ainda.'
