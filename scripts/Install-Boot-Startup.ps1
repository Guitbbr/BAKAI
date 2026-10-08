param([string]$RuntimeUser='',[switch]$PasswordLogon)
$ErrorActionPreference='Stop'
$bakaiRoot=Split-Path $PSScriptRoot -Parent
$bakaiBootData=Join-Path $bakaiRoot 'data\boot'
New-Item -ItemType Directory -Path $bakaiBootData -Force | Out-Null
$bakaiIdentity=[System.Security.Principal.WindowsIdentity]::GetCurrent()
$bakaiPrincipal=New-Object System.Security.Principal.WindowsPrincipal($bakaiIdentity)
if(-not $bakaiPrincipal.IsInRole([System.Security.Principal.WindowsBuiltInRole]::Administrator)){
    throw 'PENDING ADMIN: execute este instalador como Administrador. Não envie senha Windows ao chat.'
}
$bakaiExisting=Get-ScheduledTask -TaskName 'BAKAI-Worker-01' -ErrorAction Stop
if(-not $RuntimeUser){$RuntimeUser=$bakaiExisting.Principal.UserId}
if($RuntimeUser -ne $bakaiExisting.Principal.UserId){throw 'Runtime identity change requires separate review'}
# Resolve the existing account rather than registering an ambiguous short name.
$bakaiAccount=[System.Security.Principal.NTAccount]::new($RuntimeUser)
$bakaiRuntimeSid=$bakaiAccount.Translate([System.Security.Principal.SecurityIdentifier])
$RuntimeUser=$bakaiRuntimeSid.Translate([System.Security.Principal.NTAccount]).Value
$bakaiLogonType=2
$bakaiRegistrationPassword=$null
if($PasswordLogon){
    $bakaiLogonType=1
    Write-Host "Conta de execucao: $RuntimeUser. Digite a senha dessa conta Windows (nao PIN, nao senha BAKAI, nao senha Admin)."
    Write-Host 'Entrada oculta. A senha sera entregue ao Agendador do Windows; nao sera gravada nos arquivos BAKAI.'
    $bakaiSecurePassword=Read-Host 'Senha Windows da conta de execucao' -AsSecureString
    if($bakaiSecurePassword.Length -eq 0){throw 'Senha vazia: nenhuma tarefa alterada.'}
    $bakaiRegistrationPassword=[System.Net.NetworkCredential]::new('',$bakaiSecurePassword).Password
}
$bakaiBackupXml=Join-Path $bakaiBootData 'startup-before.xml'
if(-not(Test-Path -LiteralPath $bakaiBackupXml)){Export-ScheduledTask -TaskName 'BAKAI-Worker-01' | Set-Content -LiteralPath $bakaiBackupXml -Encoding utf8}
$bakaiService=New-Object -ComObject 'Schedule.Service';$bakaiService.Connect();$bakaiFolder=$bakaiService.GetFolder('\')
function New-BakaiDefinition([string]$module,[bool]$boot){
    $definition=$bakaiService.NewTask(0)
    $definition.Principal.UserId=$RuntimeUser
    $definition.Principal.LogonType=$bakaiLogonType # Limited runtime; either mode must pass the probe.
    $definition.Principal.RunLevel=0
    $definition.Settings.Enabled=$true;$definition.Settings.Hidden=$true
    $definition.Settings.ExecutionTimeLimit='PT0S';$definition.Settings.MultipleInstances=2
    $definition.Settings.DisallowStartIfOnBatteries=$false;$definition.Settings.StopIfGoingOnBatteries=$false
    $definition.Settings.RestartCount=3;$definition.Settings.RestartInterval='PT1M'
    if($boot){$trigger=$definition.Triggers.Create(8);$trigger.Enabled=$true;$trigger.Delay='PT30S'}
    $action=$definition.Actions.Create(0)
    $action.Path='C:\BAKAI\runtime\python-3.13.16\pythonw.exe'
    $action.Arguments='-m '+$module;$action.WorkingDirectory=$bakaiRoot
    return $definition
}
# The old healthy supervisor stays running throughout validation.
$bakaiProbe=Join-Path $bakaiBootData 'probe.json'
if(Test-Path -LiteralPath $bakaiProbe){Move-Item -LiteralPath $bakaiProbe -Destination (Join-Path $bakaiBootData ('probe-before-'+[guid]::NewGuid().ToString('N')+'.json'))}
try {
    $bakaiProbeTask=$bakaiFolder.RegisterTaskDefinition('BAKAI-Boot-Probe',(New-BakaiDefinition 'bakai.boot_probe' $false),6,$RuntimeUser,$bakaiRegistrationPassword,$bakaiLogonType,[Type]::Missing)
} catch {
    $bakaiFailure=@{state='FAIL_PROBE_REGISTRATION';existing_task_preserved=$true;runtime=$RuntimeUser;runtime_sid=$bakaiRuntimeSid.Value;installer_identity=$bakaiIdentity.Name;installer_elevated=$bakaiPrincipal.IsInRole([System.Security.Principal.WindowsBuiltInRole]::Administrator);hresult=$_.Exception.HResult;error=$_.Exception.Message;timestamp=(Get-Date).ToUniversalTime().ToString('o')}
    try {$bakaiFailure.folder_security=$bakaiFolder.GetSecurityDescriptor(7)} catch {$bakaiFailure.folder_security='UNAVAILABLE'}
    $bakaiFailure | ConvertTo-Json | Set-Content (Join-Path $bakaiBootData 'install-failure.json') -Encoding utf8
    throw 'FAIL: registro da tarefa de teste recusado. Tarefa principal preservada; diagnostico salvo em data\boot\install-failure.json. Nao altere permissoes nem reinicie o computador.'
}
$bakaiProbeTask.Run($null) | Out-Null
$bakaiProbeLimit=(Get-Date).AddSeconds(45)
while(-not(Test-Path -LiteralPath $bakaiProbe) -and (Get-Date) -lt $bakaiProbeLimit){Start-Sleep -Seconds 1}
if(-not(Test-Path -LiteralPath $bakaiProbe)){throw 'Unattended probe did not finish. Existing login startup preserved.'}
$bakaiProbeResult=Get-Content -LiteralPath $bakaiProbe -Raw | ConvertFrom-Json
if(-not $bakaiProbeResult.sqlite -or -not $bakaiProbeResult.cloud_https -or -not $bakaiProbeResult.bridge_config){throw 'Unattended probe failed. Existing startup preserved; inspect data\boot\probe.json.'}
# Cloud backup uses user Credential Manager; preserve it instead of silently degrading.
if(-not $bakaiProbeResult.cloud_backup_user_credential){throw 'User cloud-backup credential unavailable in unattended logon. Existing startup preserved; do not send credentials to chat.'}
$bakaiDefinition=New-BakaiDefinition 'bakai.watchdog' $true
$bakaiDefinition.RegistrationInfo.Description='BAKAI before-login supervisor; limited owner runtime; validated unattended logon; worker/bridge/mobile/backup scheduler.'
try {
    $bakaiFolder.RegisterTaskDefinition('BAKAI-Worker-01',$bakaiDefinition,6,$RuntimeUser,$bakaiRegistrationPassword,$bakaiLogonType,[Type]::Missing) | Out-Null
} finally {
    $bakaiRegistrationPassword=$null
    if($bakaiSecurePassword){$bakaiSecurePassword.Dispose()}
}
$bakaiReceipt=@{state='INSTALLED_PENDING_BOOT_TEST';mode=$(if($PasswordLogon){'Password'}else{'S4U'});runtime=$RuntimeUser;trigger='AtStartup';interactive_login_required=$false;auto_login_enabled=$false;previous_task_xml=$bakaiBackupXml;timestamp=(Get-Date).ToUniversalTime().ToString('o')}
$bakaiReceipt|ConvertTo-Json | Set-Content (Join-Path $bakaiBootData 'install-receipt.json') -Encoding utf8
Write-Output 'Installed. Current healthy process preserved. Controlled reboot still requires clean Git, fresh verified backup and preserved access.'
