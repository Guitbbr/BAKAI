$ErrorActionPreference='Stop'
$bakaiRoot=Split-Path $PSScriptRoot -Parent
$bakaiConfig=Get-Content -LiteralPath (Join-Path $bakaiRoot 'config\local.json') -Raw | ConvertFrom-Json
if(-not(Test-Path -LiteralPath $bakaiConfig.python)){throw 'Runtime Python indisponível. Atualize config/local.json.'}
Set-Location -LiteralPath $bakaiRoot
& $bakaiConfig.python -m bakai.watchdog
