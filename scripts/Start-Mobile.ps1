$ErrorActionPreference='Stop'
$bakaiMobileRoot=Split-Path $PSScriptRoot -Parent
$bakaiMobileListener=Get-NetTCPConnection -State Listen -LocalPort 8792 -ErrorAction SilentlyContinue
if($bakaiMobileListener){
    $bakaiMobileExisting=Get-CimInstance Win32_Process -Filter ('ProcessId='+$bakaiMobileListener.OwningProcess)
    if($bakaiMobileExisting.CommandLine -notmatch '-m bakai\.mobile$'){throw 'Mobile port already belongs to another application'}
    return
}
Start-Process -FilePath 'C:\BAKAI\runtime\python-3.13.16\pythonw.exe' -ArgumentList '-m','bakai.mobile' -WorkingDirectory $bakaiMobileRoot -WindowStyle Hidden | Out-Null
