<#
  BAKAI Control - servico de status do MiniPC (somente leitura)
  ---------------------------------------------------------------
  Responde GET /status com JSON para o app BAKAI, via Tailscale.
  NAO apaga, NAO move, NAO le conteudo de arquivos do acervo.
  NUNCA toca em nenhuma pasta BAKAI_VAULT.
  Unica leitura: espaco dos discos, tempo ligado e a CONTAGEM de
  linhas do hashes.csv da auditoria (se existir).

  Uso (instalar depois, com calma):
    powershell -NoProfile -ExecutionPolicy Bypass -File bakai-status.ps1
  Escuta somente no IP Tailscale do MiniPC (rede privada).
#>
param(
    [string]$BindIp = "100.114.143.97",
    [int]$Port = 8787,
    [string]$HashesCsv = "C:\Users\admin\bakai-audit\hashes.csv"
)

$listener = New-Object System.Net.HttpListener
$listener.Prefixes.Add("http://${BindIp}:${Port}/")
$listener.Start()
Write-Host "BAKAI status ouvindo em http://${BindIp}:${Port}/status (Ctrl+C para parar)"

while ($listener.IsListening) {
    $ctx = $listener.GetContext()
    try {
        if ($ctx.Request.Url.AbsolutePath -ne "/status") {
            $ctx.Response.StatusCode = 404
            $ctx.Response.Close()
            continue
        }
        $disks = @()
        foreach ($d in Get-PSDrive -PSProvider FileSystem) {
            if ($null -ne $d.Used -and $null -ne $d.Free) {
                $disks += [ordered]@{
                    name        = "$($d.Name):"
                    free_bytes  = [int64]$d.Free
                    total_bytes = [int64]($d.Used + $d.Free)
                }
            }
        }
        $compared = 0
        if (Test-Path $HashesCsv) {
            $compared = [Math]::Max(0, (Get-Content $HashesCsv | Measure-Object -Line).Lines - 1)
        }
        $os = Get-CimInstance Win32_OperatingSystem
        $uptime = [int64]((Get-Date) - $os.LastBootUpTime).TotalSeconds
        $payload = [ordered]@{
            status         = "online"
            hostname       = $env:COMPUTERNAME
            uptime_seconds = $uptime
            disks          = $disks
            cleanup        = [ordered]@{
                files_compared = $compared
                running        = $false
            }
            timestamp      = (Get-Date).ToString("yyyy-MM-ddTHH:mm:ssK")
        }
        $json = $payload | ConvertTo-Json -Depth 4
        $bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
        $ctx.Response.ContentType = "application/json; charset=utf-8"
        $ctx.Response.OutputStream.Write($bytes, 0, $bytes.Length)
        $ctx.Response.Close()
    } catch {
        try { $ctx.Response.StatusCode = 500; $ctx.Response.Close() } catch {}
    }
}
