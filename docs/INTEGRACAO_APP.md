# Integração BAKAI antigo ↔ BAKAI novo (app Android)

Auditoria e integração feitas em 2026-12-30. Um código único, nada do
antigo apagado (nenhum arquivo comprovadamente inútil foi encontrado).

## O que cada parte é

| Parte | Onde | Papel |
|---|---|---|
| Automation Studio | `bakai/`, `apps/`, `cloud/`, `scripts/`, `tests/` | Núcleo Python no MiniPC (fila, worker, servidores locais, backup, Career Engine), dashboard web, PWA mobile, control plane Cloudflare |
| App Android | `bakai-app/` | Terminal de controle no celular: BAKAI Control, Idea Hub, PIN local, mascote Asteroid; distribuído por Release + Obtainium |

## Pontes reais (hoje)

- **BAKAI Control → MiniPC:** o app consulta o serviço de status somente
  leitura `bakai-app/server/bakai-status.ps1` (porta 8787) pela rede
  privada Tailscale. Sem o serviço instalado no MiniPC, o app mostra
  honestamente "MiniPC não alcançado" — nenhum número inventado.
- **Idea Hub:** local-first no celular (offline, custo R$ 0). Sincronizar
  com o MiniPC é o próximo passo depois do app funcional.

## Próximas pontes (desenhadas, não fingidas)

1. **App consumir `/api/state`** do servidor mobile antigo
   (`bakai/mobile.py`, porta 8792, pensado para a tailnet): decisões,
   inbox e execução do Automation Studio dentro do app nativo,
   substituindo a carcaça PWA de `apps/mobile/`.
2. **Control plane `cloud/`** (Cloudflare, com autenticação) como caminho
   fora da tailnet — combina com o plano Tailscale primeiro, Cloudflare
   gratuito depois. Nunca expor MCP/servidor sem autenticação.
3. **MCP Studio:** estudar e renovar o servidor MCP existente no MiniPC e
   controlá-lo pelo app, com segurança e privacidade.

## Publicação do app

Tag `v*` → `.github/workflows/build-apk.yml` compila e publica `BAKAI.apk`
numa GitHub Release → Obtainium (adicionado pela URL do repositório)
detecta e atualiza sozinho. Sem os secrets de assinatura, sai o APK debug
como reserva; a assinatura definitiva fica fora do repo
(ver `bakai-app/docs/ASSINATURA.md`).
