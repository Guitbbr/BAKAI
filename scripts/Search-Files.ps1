param([Parameter(Mandatory=$true)][string]$Query)
$everything='C:\BAKAI\tools\Everything\Everything.exe'
if(-not(Test-Path -LiteralPath $everything)){throw 'Everything portable não encontrado'}
# On-demand UI only; no server/plugin, network port or background autostart.
Start-Process -FilePath $everything -ArgumentList @('-search',('"'+$Query.Replace('"','')+'"'))
