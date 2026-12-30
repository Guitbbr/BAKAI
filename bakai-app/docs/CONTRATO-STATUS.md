# Contrato do BAKAI Control (app ↔ MiniPC)

O app pergunta, o MiniPC responde. Simples assim.

- **Pedido:** `GET http://100.114.143.97:8787/status` (somente via Tailscale)
- **Resposta:** JSON somente leitura, sem nenhum dado privado.

```json
{
  "status": "online",
  "hostname": "MINIPC",
  "uptime_seconds": 123456,
  "disks": [
    { "name": "C:", "free_bytes": 95000000000, "total_bytes": 256000000000 },
    { "name": "D:", "free_bytes": 0, "total_bytes": 320000000000 }
  ],
  "cleanup": { "files_compared": 1507, "running": true },
  "timestamp": "2026-12-27T22:45:00-03:00"
}
```

Regras:
- O servidor (`server/bakai-status.ps1`) só lê espaço de disco, tempo
  ligado e a contagem de linhas do `hashes.csv`. Não lê conteúdo do
  acervo e **nunca toca em `BAKAI_VAULT`**.
- Escuta apenas no IP Tailscale: ninguém fora da rede privada alcança.
- Futuro (Cloudflare): o mesmo JSON passa a ser servido por HTTPS atrás
  do Cloudflare Access; o app só troca o endereço na tela do Control.
