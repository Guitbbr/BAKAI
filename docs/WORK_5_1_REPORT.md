# BAKAI Work 5.1 — publicação real e execução remota

Relatório incremental de 06/10/2026. Integração técnica comprovada; WorkingSP PENDING REAL DATA. GitHub concluído anteriormente foi preservado, sem repetir login/criação/clone.

| Verificação | Estado | Evidência desta retomada |
|---|---|---|
| CLOUDFLARE AUTH | PASS | Wrangler OAuth e publicação confirmados |
| SUPABASE | PASS | Um projeto BAKAI, jjjfwdtkpkqjfmexhkbx, sa-east-1, ACTIVE_HEALTHY; organização fpmdzqhlsdtdxevijkuf com plan=free confirmado pela API |
| MIGRATIONS | PASS | 001/002/003 aplicadas; três entradas no histórico; dez tabelas com RLS |
| PUBLIC URL | PASS | https://bakai-control-plane.bakai-guitbbr.workers.dev/ |
| ADMIN LOGIN | PASS | API e navegador; único ADMIN; cadastro público desativado |
| MOBILE | PASS em simulação | Site real 390×844; telas principais sem overflow horizontal. Aparelho físico do usuário não testado |
| BAKAI-WORKER-01 / HEARTBEAT | PASS | MINIPC real, ONLINE após restauração; versão 0.3.0; métricas e last_seen; HTTPS outbound |
| REMOTE HEALTH | PASS | 49b10e3145814ac1a9f9b4f1f8dd02e3; SUCCEEDED; execução 21,179 ms |
| REMOTE DATA CHECK | PASS | e0e415f6f43d4669b3a9b130a72a7d3b; SUCCEEDED; 67,782 ms; CSV sintético de duas linhas |
| OFFLINE TEST | PASS | Conector suspenso; API exibiu OFFLINE; restauração exibiu ONLINE; histórico permaneceu |
| RETRY | PASS | Falha injetada antes do primeiro finish; outbox persistiu no disco; reenvio ao provedor concluiu SUCCEEDED com uma run |
| HISTORY PERSISTENCE | PASS | Três execuções preservadas após reinício do conector e novo login |
| BACKUP / RESTORE | PASS local | Backup final em data/work51-final-backup.json; hash, manifesto, SQLite e smoke test conferidos |
| GITHUB | PASS | Guitbbr/BAKAI PRIVATE; atualização após auditoria; hash final em config/build.json |
| WORKINGSP | PENDING REAL DATA | Nenhuma rotina, tempo, regra, amostra ou autorização inventados |

Alterações desta retomada: Supabase real criado e migrations registradas; ADMIN criado, signup desativado; painel/API publicados; secrets no Cloudflare; MiniPC conectado pelo watchdog existente. Nenhuma porta do roteador aberta, SQLite não exposto. Configuração pública de deploy contém URL, chave publishable e identificadores; service role/token do worker privados.

O teste real revelou Cloudflare 1010 para o User-Agent Python genérico; transporte agora identifica BAKAI-Worker/5.1. Overview exibe worker/estado/heartbeat; Jobs identifica DEMO e timestamps/duração. A CLI db query travou em Initialising login role; tentativas encerradas e migrations aplicadas pela Management API oficial usando exclusivamente a autenticação autorizada. A conexão Edge antiga permanece indisponível; navegador integrado validou a publicação.

Validação: 38 testes Python e dez testes do backend/painel PASS, mais provas reais acima. Evidências privadas: data/work51-cloud-real.json, work51-offline-retry.json, work51-supabase-schema.json e work51-mobile-layout.json. Não contêm passwords ou tokens de sessão.

CURRENT COST: estimativa adicional R$0/mês dentro das quotas Free, excluindo equipamento/energia/internet. Supabase Free confirmado por API. Nenhum cartão/domínio/upgrade/assinatura paga solicitado. Cloudflare Billing retornou 403; plano Workers e fatura não comprovados pela autorização atual. Entitlements vazio também não prova custo zero. Conferência de Workers Free no painel: PENDING USER. Limites em COST_GUARD.md.

PENDING USER: abrir no próprio celular; obter senha ADMIN pelo arquivo local privado .secrets/admin-login.json e guardá-la em gerenciador pessoal; conferir Workers Free no Cloudflare. Não enviar senha ao chat. Revisão automática bloqueou preparação de atalho que copiaria senha; ação não executada.

WHAT IS FULLY OPERATIONAL: painel HTTPS/login ADMIN/banco de controle, jobs DEMO, heartbeat real, execução outbound, resultado/histórico remoto, supervisão local e backup/restauração local.

WHAT IS STILL LOCAL-ONLY: SQLite operacional, arquivos privados, runtime Python e execução física. D: é backup local. Teste de backup restaura fonte/configuração segura e SQLite; não é recuperação integral do Postgres cloud ou usuários Auth. Migrations restauram estrutura, não histórico. Exportação periódica/restauração integral cloud permanece pendência antes de operação comercial.

WHAT WOULD BREAK IF MINIPC DIED: execução de novos jobs/heartbeat/acesso a arquivos privados e runtime. Painel e registros já gravados no Supabase permanecem; worker ficará OFFLINE. Reposição exige máquina/runtime/configuração privada/token. GitHub recupera fonte, não segredos. D: deve sobreviver fisicamente; upload OneDrive de fonte não comprovado.

NEXT BUSINESS BOTTLENECK: cinco dados reais WorkingSP em working-sp/COLETA_CURTA.md. Receita R$0; clientes pagantes zero; três DEMOs não comprovam benefício comercial.
NEXT REQUIRED USER ACTION: abrir no celular e testar seu próprio ADMIN. Nenhum OAuth pendente para a integração.
GIT HEAD: baseline 45446f8; hash final em config/build.json e histórico Git; relatório não contém seu próprio hash.
STOP RULE: integração demonstrada; nenhuma feature adicional para preencher tempo. Pendências de aparelho físico/cobrança/acesso pessoal/backup integral cloud explícitas; prontidão comercial PARTIAL.
