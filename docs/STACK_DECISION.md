# Stack V0 — proposta, sem contas criadas
Preferência: GitHub privado + Cloudflare Workers + Supabase + TypeScript; Python somente para processamento quando útil. Custo contratado nesta rodada: R$0; eletricidade, internet e trabalho não quantificados.
GitHub Free permite repositórios privados: https://docs.github.com/en/get-started/learning-about-github/githubs-plans
Cloudflare tem nível gratuito com quotas: https://developers.cloudflare.com/workers/platform/pricing/
Supabase tem plano gratuito com limites: https://supabase.com/pricing
Projetos gratuitos podem pausar por baixa atividade: https://supabase.com/docs/guides/platform/free-project-pausing
Backups/exportação precisam de desenho próprio: https://supabase.com/docs/guides/platform/backups
Fontes oficiais consultadas em 05/10/2026; rever quotas no momento da criação. Não tratar free tier como SLA nem backup automático como garantia.
Alternativas: Cloudflare D1 reduz serviços mas SQLite e bindings ampliam migração em relação a Postgres; VPS oferece processos Python permanentes mas exige operação e custo fixo; servidor exclusivamente local depende do MiniPC e contraria recuperação. Supabase selecionado por Postgres exportável/Auth integrado, aceitando risco de pausa e trabalho de migração de Auth/Storage.
Portabilidade: SQL de migrações versionado, export CSV/JSON, dumps Postgres e cópias dos objetos; adaptadores isolados para provedor. Python não é processo permanente dentro do Worker TypeScript.
Adiar n8n. Se necessário para uso comercial futuro, revisar licença oficial vigente antes de credenciais/workflows de clientes.
