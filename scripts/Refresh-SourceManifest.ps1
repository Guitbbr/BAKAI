$ErrorActionPreference='Stop'
$bakaiRoot=Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $bakaiRoot
$sourceFiles=@((& git ls-files) | Sort-Object)
if($LASTEXITCODE -ne 0){throw 'Git required only during development'}
[ordered]@{files=$sourceFiles;format=1;purpose='Allowlisted source snapshot without runtime Git'} | ConvertTo-Json -Depth 3 | Set-Content -LiteralPath 'config\source-files.json' -Encoding utf8
@{commit=(& git rev-parse HEAD);stamped_at=(Get-Date).ToUniversalTime().ToString('o')} | ConvertTo-Json | Set-Content -LiteralPath 'config\build.json' -Encoding utf8
