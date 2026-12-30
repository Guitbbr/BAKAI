# BAKAI — código único (antigo + novo)

Um repositório só para o ecossistema BAKAI inteiro:

- **`bakai-app/`** — app Android novo (BAKAI Control, Idea Hub, PIN local,
  mascote Asteroid), distribuído por GitHub Release + Obtainium.
  Baixar/atualizar: adicione https://github.com/Guitbbr/BAKAI no Obtainium.
- **`bakai/`, `apps/`, `cloud/`, `scripts/`, `tests/`, `docs/`** — o BAKAI
  Automation Studio original (núcleo Python, dashboard, PWA mobile,
  control plane Cloudflare), preservado e reaproveitado.
- **`.github/workflows/build-apk.yml`** — compila o APK e publica a Release
  a cada tag `v*`. O `ci.yml` original continua rodando os testes.
- Mapa de como o antigo e o novo se conectam: [docs/INTEGRACAO_APP.md](docs/INTEGRACAO_APP.md)

---

# BAKAI Automation Studio

Painel cloud e MiniPC worker para executar e acompanhar automações. Workspace: C:\BAKAI\bakai. Inicialização após login Windows. Core congelado; piloto real pendente, clientes pagantes 0, receita R$0.

## Comece aqui

- [Open Cloud — abrir BAKAI](https://bakai-control-plane.bakai-guitbbr.workers.dev/)
- [Quickstart — seis passos](docs/BAKAI_QUICKSTART.md)
- [Visual Guide — manual principal](docs/BAKAI_GUIA_VISUAL.md) · [HTML local](docs/BAKAI_GUIA_VISUAL.html)
- [Architecture — onde tudo funciona](docs/ARCHITECTURE.md)
- [Current Status — Work 7](docs/WORK_7_REPORT.md)
- [Commercial Pilot — proposta inicial](docs/FIRST_COMMERCIAL_PROPOSAL.md) · [coleta WorkingSP](working-sp/MENSAGEM_COLETA.md)

Recuperação: [cloud](docs/CLOUD_RECOVERY.md), [novo worker](docs/NEW_WORKER_RECOVERY.md). Atalhos operacionais organizados na pasta BAKAI da Área de Trabalho deste MiniPC.

Career Engine V1 local: [manual e limites](docs/CAREER_ENGINE.md). CVs e fila são privados; abertos pelos atalhos da Área de Trabalho. Nenhuma candidatura automática.

Supreme 1.1: [Mobile privado, IA local e handshake](docs/BAKAI_SUPREME_1_1.md). Não expor painel local antigo; acesso mobile somente pela tailnet autorizada.

Supreme 2.0: [relatório incremental](docs/BAKAI_SUPREME_2_REPORT.md) · [protocolo HUB](docs/hub/HUB_STATE.md) · [comandos](docs/BAKAI_BONUS_COMMANDS.md).

Supreme 2.1: [execution fabric](docs/BAKAI_SUPREME_2_1_REPORT.md) · [power recovery](docs/POWER_RECOVERY.md).
Estado mais recente: [State Sync + Citrus / Violet](docs/BAKAI_THEME_SYNC_REPORT.md) · [tema compartilhado](docs/UI_THEME.md). Poco/mobile real use PASS por confirmacao humana; acesso nao e bloqueio atual.
