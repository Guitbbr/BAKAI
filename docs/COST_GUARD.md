# BAKAI — Free-tier MVP
Fontes oficiais conferidas em 06/10/2026. Supabase BAKAI em São Paulo com plan=free confirmado pela API; painel/API Cloudflare publicados em workers.dev. Nenhum cartão, upgrade ou domínio contratado nesta missão. Cloudflare Billing retornou 403 e Entitlements vazio não comprova plano/custo; conferir Workers Free no painel (PENDING USER). R$0 é previsão condicionada a planos Free e quotas; não é promessa de gratuidade permanente. MiniPC, energia e internet têm custos próprios.

| Serviço | Limite relevante | Alerta de planejamento |
|---|---|---|
| GitHub Free | Repositórios privados; 2.000 minutos Actions/mês | 70% da quota efetiva da conta; conferir peso/cobrança do runner |
| Cloudflare Workers Free | 100.000 requests/dia; 10 ms CPU por invocação | 70.000 requests/dia ou erros de CPU |
| Supabase Free | Banco 500 MB; arquivos 1 GB; egress 5 GB; até dois projetos ativos | Banco 350 MB; arquivos 700 MB; egress 3,5 GB |

Esses alertas são regras operacionais documentadas, não medições automáticas já integradas. Verificar uso nos painéis dos provedores; quotas podem ser compartilhadas com outros projetos. A medição real de CPU do Worker continua pendente do deploy.

Supabase Free pode pausar após uma semana de inatividade e não inclui backups automáticos de banco. Work 6 implementa exportação diária da aplicação e teste de restauração isolada via API oficial, enquanto o MiniPC/credencial estiverem disponíveis. Auth e arquivos continuam separados; sincronização off-site não comprovada. Não substituir essa proteção apenas por migrations: elas recuperam estrutura, não histórico.

Polling configurado para 15 segundos: heartbeat + claim dão aproximadamente 11.520 chamadas/dia por worker ocioso, antes de jobs, painel e tráfego externo. O painel aberto a cada 30 segundos acrescenta aproximadamente 2.880 chamadas/dia; o backend faz várias consultas ao Supabase por atualização. Isso é estimativa de tráfego, não medição de conta nem garantia de quota. Evitar polling de um segundo, duplicação de conectores e jobs contínuos de demonstração.

Não ativar plano pago, add-on, domínio próprio, Codespaces ou upgrade automático. Não cadastrar cartão. Antes de publicar, verificar plano e controles de gastos disponíveis nas contas. Se um recurso exigir pagamento, marcar PENDING USER; aprovação dos serviços gratuitos não autoriza custos. Ao atingir alerta: medir causa, reduzir chamadas/tamanho e apresentar custo real antes de qualquer upgrade. Não apagar evidências para liberar espaço automaticamente.

Fontes: [GitHub plans](https://docs.github.com/en/get-started/learning-about-github/githubs-plans), [Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/), [Supabase pricing](https://supabase.com/pricing). Região proposta: [São Paulo, sa-east-1](https://supabase.com/docs/guides/platform/regions).
