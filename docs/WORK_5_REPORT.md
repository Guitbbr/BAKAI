# BAKAI Work 5.0 — relatório incremental
06/10/2026. **PARTIAL — go-live ainda não realizado.** Referência anterior: Work 4.0 e POST_WORK_4_INCREMENTAL.md. Esta missão permanece aberta até o celular mostrar um MiniPC real executando jobs pela nuvem.

GITHUB: PENDING USER. CLI conferida novamente e sem autenticação. Fluxo device iniciado; Guilherme adiou logins. Processo encerrado para não deixar autorização temporária esperando indefinidamente. Recomeçar com código novo quando disponível.

REPOSITORY PRIVATE: NO. Criação BAKAI PRIVATE e envio do código revisado foram explicitamente aprovados nesta conversa. Nenhum remote ou push realizado.

SUPABASE: PENDING USER. Um projeto BAKAI Free em São Paulo aprovado; nenhum projeto criado. Migrations 001/002/003 e schema de referência preparados. RLS/RPC/Auth em provedor real: NOT RUN.

CLOUDFLARE: PENDING USER. Painel/API Free e publicação aprovados. Wrangler 4.147.0 instalado somente para desenvolvimento; empacotamento dry-run PASS, sem publicação. Node portátil oficial separado do runtime operacional Python; checksum do download conferido.

PUBLIC ADMIN URL: NONE. A publicação proposta usa a URL gratuita `bakai-control-plane.<conta>.workers.dev`, ainda indisponível. O desenho com `pages.dev` representa o mesmo acesso web desejado; usar um Worker para painel e API mantém a implementação existente e evita separar duas publicações neste MVP.

LOGIN: PARTIAL. API recusa anônimo/outro usuário; login visual testado com credenciais sintéticas em fixture local. Login Supabase ADMIN real ainda não realizado. Tokens do painel ficam em memória; recarregar requer novo login, sem apagar histórico do banco.

MOBILE: PARTIAL. Viewport 390×844 verificada em navegador: login sintético, sete áreas, criação de fila DEMO e saída, sem overflow horizontal. Fixture explicitamente marcada TESTE LOCAL; nenhuma execução remota simulada foi registrada como real. Evidência privada: data/work5-mobile-validation.json. Celular externo/cloud: NOT RUN.

WORKER: PASS LOCAL. MiniPC, worker, watchdog e API local ONLINE nesta etapa. Reboot real e preservação dos dados foram PASS na etapa incremental anterior; não foi repetido nesta missão. Conector cloud opcional preparado no watchdog, desativado por ausência de configuração real. Nova configuração ainda não ativada no processo operacional existente.

HEARTBEAT: PASS LOCAL / CLOUD NOT RUN. Conector anuncia identidade, hostname, versão e capacidades. Polling cloud padrão 15 segundos. API classifica OFFLINE após 30 segundos sem contato; falhas/backoff podem exceder esse limite. Confirmar comportamento real após deploy. Inicialização Windows ocorre após login; 24h/7d desassistido não comprovado.

REMOTE HEALTH JOB: NOT RUN. Botão e criação admin autorizada preparados/testados localmente; provedor indisponível nesta etapa.

REMOTE DATA CHECK: NOT RUN. API cria apenas CSV sintético fixo. Campos extras, comando arbitrário e envio de conteúdo real rejeitados. Teste HTTP outbound DEV passou, incluindo início/duração de execução.

CLOUD SOURCE OF TRUTH: NO AT PRESENT. Arquitetura preparada; jobs/runs/workers/pilots ainda sem banco cloud provisionado. Piloto/SQLite local permanecem locais. GitHub ainda não é fonte remota efetiva do código.

BACKUP: validação final e referência do arquivo serão registradas na atualização incremental deste relatório; nenhuma versão antiga será removida. Manifesto inclui migrations, configuração não secreta, lock de dependências e runbooks. Segredos/config cloud privada, node_modules e dados originais continuam excluídos da cópia de fonte.

RESTORE: backup padrão anterior PASS; nova versão será validada em pasta temporária. Exportação e restauração Supabase: NOT RUN. Não confundir recuperação de schema com recuperação de dados.

SECURITY: allowlist mantida; tokens separados, service key apenas backend; configuração do MiniPC rejeita campos extras e exige token hexadecimal específico de 64 caracteres e HTTPS. .gitignore ampliado para *.env, configuração cloud privada e estado Wrangler. Auditoria atual de arquivos/histórico será registrada antes de qualquer futuro push; busca de padrões não garante ausência universal de segredos.

FREE-TIER COST: nenhum recurso cloud criado nesta etapa; nenhum plano pago, cartão, domínio ou add-on contratado. Previsão R$0 condicionada a Free/quota disponível. COST_GUARD.md registra limites oficiais e gatilhos de 70%; não há integração de uso real no painel ainda.

CURRENT REAL REVENUE: R$0. Paying customers: 0. WorkingSP: PENDING REAL DATA. Nenhum tempo/ganho/arquivo/regra real inventado.

FIRST CUSTOMER READY: NO. Checklist em FIRST_CUSTOMER_READY.md, com integração/backup cloud e piloto autorizado pendentes.

PENDING USER: logins GitHub/Supabase/Cloudflare e autorização CLI indispensável, adiados explicitamente. Aprovação Free/publicação já recebida e não precisa ser repetida dentro do mesmo escopo. Dados WorkingSP não bloqueiam o go-live.

NEXT BUSINESS ACTION: coletar os cinco itens em working-sp/COLETA_CURTA.md quando o responsável puder. Não solicitar isso durante os logins.

NEXT TECHNICAL ACTION: após autenticação, provisionar apenas os recursos aprovados, aplicar migrations, verificar RLS/Auth, publicar, configurar conector e executar HEALTH_REPORT → DATA_CHECK DEMO. Testar histórico após novo login, OFFLINE → ONLINE sem parar serviços essenciais e restauração cloud.

CURRENT GIT HEAD: baseline 6eb854a. O hash final desta entrega é registrado em config/build.json local e na resposta da conversa; o relatório versionado não tenta conter o próprio hash de commit.

## O que mudou nesta etapa
- Painel de leitura tornou-se candidato capaz de criar DEMO admin predefinida, com Overview, Workers, Jobs, Runs, Pilot, Metrics e System. Conteúdo é renderizado como texto; caracteres corrigidos para UTF-8.
- API não confirma job quando o banco falha; retorna erro de indisponibilidade sem expor detalhes privados.
- Migration 003 acrescenta client_id e timestamps, claim por capacidades e registro de falhas por reserva expirada. SQL ainda requer execução e testes reais no provedor.
- Bridge acrescenta capacidades e medição de início/duração ao resultado. Watchdog pode supervisionar conector configurado, mantendo serviços locais quando configuração é rejeitada.
- Configuração/lock de deploy, preflight/dry-run, runbook, limites Free e checklist comercial preparados. Não há CRM, app nativo, branding novo, portal cliente ou scheduler complexo.

Validação de código: 38 testes Python e 10 JavaScript; empacotamento Cloudflare PASS. Testes do provedor, exportação cloud e retomada operacional com conector configurado continuam separados e pendentes.

## Red team
1. Dependência do MiniPC: execução, arquivos privados e SQLite de piloto ainda locais. Nuvem ainda não provisionada; não afirmar substituição totalmente comprovada.
2. MiniPC indisponível por sete dias: atualmente não há operação cloud. Após go-live, jobs aguardam e worker fica OFFLINE; dados locais privados dependem do backup próprio. Não garantir disponibilidade do Free após inatividade.
3. Supabase cai: não há consulta/claim/resultado cloud confirmado; conector usa backoff/outbox, mantendo serviços locais. Retomar sem duplicar jobs de resultado incerto.
4. Cloudflare cai: celular e API ficam indisponíveis; banco não depende do MiniPC, mas acesso aguarda recuperação do backend. Runbook orienta retorno à versão anterior quando o problema for deploy.
5. Maior risco de segurança: comprometimento da conta ADMIN/service key ou token worker. Isolar chaves, limitar a allowlist, não armazenar credenciais no Git e testar autenticação/RLS real antes de liberar.
6. Maior risco comercial: nuvem pronta sem problema real validado e sem alguém disposto a pagar. WorkingSP continua candidato.
7. Primeiro custo possível: energia/internet do hardware já usado; em cloud, limites de banco/egress/requests ou necessidade de disponibilidade/backup superior ao Free. Nenhum upgrade automático autorizado.
8. Construção precoce a evitar: multi-cliente com portal, app nativo, filas sofisticadas, IA executando comandos e observabilidade pesada. Concluir o go-live aprovado antes de ampliar.
