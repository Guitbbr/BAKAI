# Arquitetura proposta
## Implementação local Work 2.1
Backend/host agent e worker em Python 3.13.16 independente, somente biblioteca padrão; frontend HTML/CSS/JavaScript sem build; SQLite/WAL para protótipo. Dashboard HTTP somente 127.0.0.1:8765, proteção de origem/Host e token CSRF de processo. Não tem login multiusuário e não é servidor de produção.
Supervisor separado mantém worker e servidor; Task Scheduler inicia supervisor no login. Backups diários aproximados enquanto ligado, com restauração automática; cópia offsite selecionada de código/docs, excluindo banco e conteúdo de arquivos.
Protocolos Queue, Database, FileStorage, Auth e AIProvider isolam pontos de troca. LocalStorage usa chaves geradas internamente. FileInspector tem registry de adaptadores; CSV é o único implementado. MockProvider não chama serviços externos.
Status definidos incluem WAITING_APPROVAL e CANCELLED, mas transições/aprovação/cancelamento por UI não estão implementados. SUCCEEDED significa inspeção concluída; relatório exige revisão humana, não aprova ação financeira. Jobs RUNNING interrompidos são marcados FAILED ao reiniciar, sem retry silencioso.
Fonte operacional local é provisória, até cloud autenticado. Não duplicar esta API na internet: implementar controle cloud de produção e adaptadores Postgres/Auth antes da migração.

## Destino cloud mantido
Monólito modular: web responsiva e API TypeScript no Cloudflare Workers; Postgres/Auth/Storage no Supabase como estado central; Git privado para código e migrações; Python worker opcional via HTTPS de saída autenticado.
Não há serviços implantados. Banco acessado por API autenticada; RLS por cliente em todas as tabelas expostas, sem credencial privilegiada no browser. Admin-only inicial com login individual e allowlist; nenhuma tela pública com dados reais.
Módulos lógicos: CLOUD (contas/clientes/estado), FORGE (desenvolvimento interno), RUNNER (runs e retries), CONNECT (adaptadores), AI (router simples), GUARD (políticas e aprovação), METER (valor e custos), WORKER (execução opcional). Não criar oito microsserviços.
Automation: id, name, client_id, trigger, inputs_schema, steps, approval_policy, worker_requirement, status, last_run, success_rate, estimated_minutes_saved, estimated_value, cost.
Run: id, automation_id, started_at, finished_at, worker_id, status, logs_redacted, ai_usage, human_intervention, result_reference. Estados queued/running/awaiting_approval/succeeded/failed/cancelled. Adicionar versão da automação, chave idempotente e lease expiráveis antes de execução distribuída.
Fila durável em Postgres, claim atômico, lease/heartbeat e retry com limite/backoff; nenhuma promessa de exactly-once. Para ações externas usar idempotência no destino e confirmação do resultado. Aprovação ligada a hash do payload, expira e invalida quando entrada muda.
Worker consulta jobs autorizados, reporta heartbeat, sem portas públicas. Estado local somente cache/spool recuperável; cloud continua autoridade. Primeiro piloto manual não exige worker 24/7.
AI ROUTER: regra determinística por padrão; adaptadores locais/remotos apenas conforme política. Registrar provider/model/task/latency/estimated_cost/success/human_correction. Não enviar dados privados a IA externa sem política aprovada.
Dashboard inicial: Overview, Clients, Automations, Runs, Approvals, Workers, Metrics, Settings, construídos apenas quando necessários. Portal cliente e editor visual adiados.
Métricas: runs, sucesso, falhas, intervenções, minutos/valor economizados, custo IA/cloud/worker, margem bruta e tempo de implantação; distinguir estimativa de medição. Negócio: clientes pagantes, receita recebida e recorrência.

Work 2.1: Parser/Schema/Rules/Findings/Report compõem Data Check. Protocolos JobRepository, FileStorage, MetricsRepository e WorkerRegistry isolam armazenamento; somente implementações locais existem. Value Meter persiste métricas por execução, separa demo/real e evidência ESTIMATED/MEASURED.

Work 3: control plane DEV separado, bridge HTTP outbound e outbox; RunRepository/ApprovalRepository/AuthProvider adicionados. Migração de estado real para cloud ainda não feita. API Cloudflare candidata em JavaScript ES modules, sem build/dependências; TypeScript dispensado nesta prova mínima, sem alterar arquitetura. Pilot Engine privado local incluído no backup SQLite, CSV declarativo e Value Meter.
