# Cloud readiness — migração preparada, publicação bloqueada
- [x] Código local funciona e interfaces JobRepository/FileStorage/MetricsRepository/WorkerRegistry existem, implementadas em SQLite/filesystem.
- [x] Schema proposto para jobs/metrics/workers com RLS fail-closed; não aplicado.
- [x] Template de ambiente sem chaves reais, CI skeleton Windows sem deploy, script deploy_cloud.ps1 -Preflight somente leitura.
- [x] GitHub CLI instalada; auth status confirmou NÃO autenticado.
- [ ] Guilherme autentica GitHub CLI; nenhuma credencial no chat.
- [ ] Aprovação explícita para publicar código em repositório PRIVADO.
- [ ] Cloudflare/Supabase criados e autenticados pelo usuário; nenhum custo aceito automaticamente.
- [ ] API cloud TypeScript de produção, login, tenant ownership/RLS policies, TLS, quotas, logs sem dados privados.
- [ ] Adapters Postgres/Supabase, storage protegido, registry e fila com leases/idempotência.
- [ ] Export/restauração em outro ambiente e teste de isolamento.
Sequência: contratos locais → mapa das tabelas/IDs → export SQLite consistente → staging Postgres → comparação de jobs/metrics → API cloud autenticada → worker outbound com escopo → teste de restore → corte explícito da autoridade para cloud.
SQLite e disco local são fonte provisória. Não colocar database/queue/logs no OneDrive, nem publicar o HTTP server padrão. O exemplo Wrangler não é uma aplicação pronta; script de deploy falha fechado.
CI só será executada após push aprovado. Esqueleto não comprova execução no GitHub. XLSX e portal cliente ficam adiados até evidência de demanda.
