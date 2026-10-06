$ErrorActionPreference='Stop'
$bakaiRoot=Split-Path $PSScriptRoot -Parent
$bakaiConfig=Get-Content -LiteralPath (Join-Path $bakaiRoot 'config/local.json') -Raw | ConvertFrom-Json
Set-Location -LiteralPath $bakaiRoot
& $bakaiConfig.python -m bakai.cloud_backup
if($LASTEXITCODE -ne 0){throw 'Cloud backup/isolated restore failed; inspect safe status, never print credentials'}
