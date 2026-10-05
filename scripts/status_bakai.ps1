$ErrorActionPreference='Stop'
try{
 $health=Invoke-RestMethod 'http://127.0.0.1:8765/api/health' -TimeoutSec 5
 $health | ConvertTo-Json -Depth 10
}catch{Write-Output '{"status":"OFFLINE","dashboard":"http://127.0.0.1:8765"}';exit 1}
