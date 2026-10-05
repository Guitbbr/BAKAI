$ErrorActionPreference='Stop'
$bakaiRoot=Split-Path $PSScriptRoot -Parent
$config=Get-Content -LiteralPath (Join-Path $bakaiRoot 'config\local.json') -Raw | ConvertFrom-Json
$service=New-Object -ComObject 'Schedule.Service'
$service.Connect()
$folder=$service.GetFolder('\')
$taskName='BAKAI-Worker-01'
try{$existing=$folder.GetTask($taskName)}catch{$existing=$null}
if($existing){throw 'Tarefa já existe. Revise antes de substituir.'}
$task=$service.NewTask(0)
$task.RegistrationInfo.Description='BAKAI local worker supervisor. Loopback only. User login, no elevated privileges.'
$task.Settings.Enabled=$true
$task.Settings.Hidden=$true
$task.Settings.ExecutionTimeLimit='PT0S'
$task.Settings.DisallowStartIfOnBatteries=$false
$task.Settings.StopIfGoingOnBatteries=$false
$task.Settings.RestartCount=3
$task.Settings.RestartInterval='PT1M'
$task.Settings.MultipleInstances=2
$task.Principal.UserId=[System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$task.Principal.LogonType=3
$task.Principal.RunLevel=0
$trigger=$task.Triggers.Create(9)
$trigger.UserId=$task.Principal.UserId
$trigger.Enabled=$true
$action=$task.Actions.Create(0)
$action.Path=$config.pythonw
$action.Arguments='-m bakai.watchdog'
$action.WorkingDirectory=$bakaiRoot
$registered=$folder.RegisterTaskDefinition($taskName,$task,6,$task.Principal.UserId,$null,3)
$registered.Run($null) | Out-Null
Write-Output 'BAKAI task registered and started at user login.'
