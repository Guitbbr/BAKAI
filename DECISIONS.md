# Decisões — 05/10/2026
DECISION: MVP local Python/SQLite/HTML sem FastAPI/React. WHY: zero dependências e prova executável no N5095. ALTERNATIVES: FastAPI e TypeScript cloud imediato. TRADEOFF: HTTP padrão só adequado a protótipo loopback; migração exige API autenticada de produção. REVERSIBLE?: sim, contratos de fila/storage/auth/IA. DATE: 2026-10-05.
DECISION: Task Scheduler com login interativo, sem senha ou elevação. WHY: simples e reversível. ALTERNATIVES: Windows Service/wrapper. TRADEOFF: requer login após reboot; não promete boot desassistido. REVERSIBLE?: sim. DATE: 2026-10-05.
DECISION: offsite somente source/docs/templates, sem DB e payloads. WHY: evitar dados privados não criptografados no OneDrive. ALTERNATIVES: backup completo criptografado. TRADEOFF: estado operacional permanece dependente do backup local até cloud/criptografia. REVERSIBLE?: sim. DATE: 2026-10-05.
DECISION: reutilizar Python/Git/Node/PowerShell empacotados. WHY: evitar duplicatas conforme missão. ALTERNATIVES: runtimes próprios. TRADEOFF: atualização/remoção do Codex pode invalidar caminhos; config local explicita dependência. REVERSIBLE?: sim. DATE: 2026-10-05.
DECISION: fundação cloud-first, monólito modular. WHY: recuperar sem MiniPC. ALTERNATIVES: oito serviços ou servidor local. TRADEOFF: dependência de contas e quotas. REVERSIBLE?: sim, via export e adaptadores. DATE: 2026-10-05.
DECISION: stack proposta GitHub/Cloudflare/Supabase/TypeScript. WHY: começar com free tiers e Postgres. ALTERNATIVES: D1/VPS. TRADEOFF: pausa free tier e migração de Auth. REVERSIBLE?: parcialmente; preservar exportações. DATE: 2026-10-05.
DECISION: recomendar validador de exportações antes de conciliação integrada. WHY: menor risco e necessidade de amostras. ALTERNATIVES: cobrança ou Pix automatizado. TRADEOFF: ganho comercial ainda não demonstrado. REVERSIBLE?: sim. DATE: 2026-10-05.
DECISION: sem LLM local/WSL/Docker agora. WHY: N5095 e foco em valor. ALTERNATIVES: inferência local. TRADEOFF: modelos externos futuros exigem política de dados. REVERSIBLE?: sim. DATE: 2026-10-05.

## Work 2.1
Python independente; backup usa allowlist de fonte sem Git operacional. CSV primeiro, XLSX futuro. Value Meter separa estimativa/medição e demo/real. Sem expansão horizontal até entrevista e amostra autorizada. Reboot permanece PENDING USER; cloud sem publicação.

## Work 3
Control plane DEV separado e polling outbound, sem serviço permanente adicional. JavaScript ES modules na API cloud candidata dispensa build para esta prova. Postgres/RLS/ADMIN propostos, não aplicados. XLSX adiado com razões em DATA_CHECK_TEMPLATES.md. Publicação/login/reboot pendentes não bloqueiam provas locais.
