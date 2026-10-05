param([ValidateSet('Health','Disk','Backup','Worker','LargeFiles','Startup','Processes','Downloads','Events','Network','Services','Search')][string]$Mode='Health',[string]$Query='')
$ErrorActionPreference='Continue'
switch($Mode){
 'Health' {Invoke-RestMethod 'http://127.0.0.1:8765/api/health' | ConvertTo-Json -Depth 8}
 'Disk' {Get-Volume | Where-Object DriveLetter | Select-Object DriveLetter,Size,SizeRemaining | ConvertTo-Json}
 'Backup' {(Invoke-RestMethod 'http://127.0.0.1:8765/api/health').backup | ConvertTo-Json -Depth 8}
 'Worker' {(Invoke-RestMethod 'http://127.0.0.1:8765/api/health').last_heartbeat | ConvertTo-Json -Depth 8}
 'LargeFiles' {Get-ChildItem -LiteralPath 'C:\BAKAI\bakai' -File -Recurse -ErrorAction SilentlyContinue | Sort-Object Length -Descending | Select-Object -First 20 FullName,Length | ConvertTo-Json}
 'Startup' {Get-CimInstance Win32_StartupCommand | Select-Object Name,Location,User | ConvertTo-Json}
 'Processes' {Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First 15 Name,Id,CPU,@{n='RAM_MB';e={[math]::Round($_.WorkingSet64/1MB,1)}} | ConvertTo-Json}
 'Downloads' {Get-ChildItem -LiteralPath (Join-Path $env:USERPROFILE 'Downloads') -File -ErrorAction SilentlyContinue | Sort-Object Length -Descending | Select-Object -First 30 Name,Length,LastWriteTime | ConvertTo-Json}
 'Events' {Get-WinEvent -FilterHashtable @{LogName='System';Level=2;StartTime=(Get-Date).AddDays(-1)} -MaxEvents 20 -ErrorAction SilentlyContinue | Select-Object TimeCreated,Id,ProviderName | ConvertTo-Json}
 'Network' {Get-NetAdapter | Select-Object Name,Status,LinkSpeed | ConvertTo-Json}
 'Services' {Get-CimInstance Win32_Service | Where-Object {$_.StartMode -eq 'Auto' -and $_.State -ne 'Running'} | Select-Object Name,State | ConvertTo-Json}
 'Search' {
  if(-not $Query){throw 'Informe -Query'}
  # Explicit BAKAI workspace only. Personal indexes remain in Everything UI.
  Get-ChildItem -LiteralPath 'C:\BAKAI\bakai' -File -Recurse -ErrorAction SilentlyContinue | Where-Object {$_.Name.Contains($Query,[StringComparison]::OrdinalIgnoreCase)} | Select-Object -First 100 FullName,Length | ConvertTo-Json
 }
}
