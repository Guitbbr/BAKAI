# BAKAI — Guia Visual

Manual principal de Guilherme. Telas reais de 07/10/2026; estado e horários mudam. A versão HTML local tem índice navegável. A pasta BAKAI na Área de Trabalho reúne os acessos.

## 1. O que é a BAKAI

A cloud recebe pedidos de automação.
O MiniPC worker executa e devolve resultados.
O dashboard acompanha trabalhos, histórico e saúde.
Backups protegem código e dados da aplicação dentro do escopo documentado.
Hoje os jobs cloud são demonstrações; o piloto real aguarda autorização e dados.

```text
CELULAR / PC
↓
BAKAI CLOUD
↓
JOBS
↓
MINIPC WORKER
↓
RESULTADO
↓
CLOUD
```

## 2. Onde a BAKAI mora

| Lugar | Função |
|---|---|
| GitHub PRIVATE | Código e documentação |
| Cloudflare | Interface web/API |
| Supabase | Login e dados cloud |
| MiniPC | Worker, bridge, watchdog e serviços locais |
| D:\Servidor\Backups\BAKAI | Backup local e subpasta cloud |
| OneDrive\BAKAI_BACKUP | Cópia externa selecionada; upload a confirmar |
| C:\BAKAI\bakai | Workspace operacional |

[Arquitetura](ARCHITECTURE.md). Atalhos não movem nem duplicam o workspace.

## 3. Como abrir a BAKAI

FAÇA 1 → abra [BAKAI Cloud](https://bakai-control-plane.bakai-guitbbr.workers.dev/).
FAÇA 2 → informe seu e-mail ADMIN e senha → **Entrar** → veja Overview.
Guarde senha no gerenciador pessoal; nunca no chat. Após recarregar/expirar, entre novamente; histórico permanece.

![Login real com campos vazios](images/01-login.png)

## 4. Overview

FAÇA → clique **Overview** → veja o resumo.

![Overview real](images/02-overview.png)

Legenda: **Nuvem Conectada** = acesso; **Worker ONLINE/heartbeat recente** = contato MiniPC; **Último trabalho** = conclusão; **Execuções/Falhas** = até 100 runs; **CLOUD BACKUP OK** = validação recente. Alertas indicam offline/falha/backup vencido. Jobs, Runs, Pilots e Metrics abrem nas abas; não há piloto ou métrica comercial real nesta captura.

## 5. Workers

FAÇA → **Workers** → encontre **BAKAI-WORKER-01**, computador MINIPC.

![Worker ONLINE real](images/03-worker-online.png)

| Estado | Significado |
|---|---|
| ONLINE | Em contato e disponível |
| BUSY | Informa ocupação/execução |
| DEGRADED | Informa condição degradada; verificar status local |
| OFFLINE | Sem contato recente, após cerca de 30 segundos |

OFFLINE: cloud e histórico podem continuar; jobs locais não executam. ONLINE não comprova precisão nem valor comercial.

## 6. Como rodar um Health Check

1. Abra painel → entre.
2. Clique **Jobs** → **DEMO: HEALTH_REPORT**, uma vez.
3. Veja novo identificador e **QUEUED** → espere worker; atualização periódica, sem duplicar cliques.
4. Veja **SUCCEEDED** → clique **Runs** → compare mesmo identificador.
5. Confira MINIPC, worker_id, CPU, memória e discos → pronto.

![Antes: Health aguardando](images/09-health-queued.png)

![Depois: Health concluído](images/10-health-succeeded.png)

Teste real desta documentação: `309e74ed46f94b0b9926dd2071cace93`, SUCCEEDED em 07/10/2026. Duração é execução, não espera total. CPU é amostra instantânea; horários exibidos terminados +00:00 são UTC. Se FAILED, abrir Runs e preservar evidência.

## 7. Jobs

Job = tarefa enviada ao worker. FAÇA → **Jobs** → leia tipo, identificador e estado.

![Jobs reais de demonstração](images/04-jobs.png)

| Estado | Ação |
|---|---|
| QUEUED | Aguardar; se demorar, conferir worker |
| RUNNING | Aguardar execução, sem duplicar pedido |
| SUCCEEDED | Abrir Runs e revisar |
| FAILED | Abrir Runs e investigar |

Botões atuais enviam apenas demonstrações predefinidas; nenhum arquivo real é enviado.

## 8. Runs

**JOB = pedido. RUN = execução/resultado.** FAÇA → **Runs** → compare identificador → leia resultado e horário.

![Histórico real e resultado Health Report](images/05-runs.png)

SUCCEEDED é conclusão técnica. Resultado real exige revisão humana. Sair do painel não apaga histórico.

## 9. Data Check

CSV → job → MiniPC → análise determinística → relatório cloud.
FAÇA → **Jobs** → **DEMO: DATA_CHECK** → espere SUCCEEDED → **Runs**.
O CSV predefinido é fictício, duas linhas, colunas nome/valor. No histórico capturado: 2 linhas, nenhuma anomalia, HUMAN_REVIEW_REQUIRED. Veja na imagem Runs a execução `e0e415f6f43d4669b3a9b130a72a7d3b`. Não demonstra valor WorkingSP. A tela cloud não permite upload de CSV real hoje.

## 10. Pilot

FAÇA → **Pilots** → veja **WORKINGSP = PENDING REAL DATA**.

![Pilots aguardando dados](images/06-pilot.png)

Piloto precisa de processo real, tempo manual MEASURED/ESTIMATED, cópia autorizada, regras, análise, revisão e valor. Tela atual informa pendência; não contém formulário de upload nem piloto real. [Cinco perguntas prontas](../working-sp/MENSAGEM_COLETA.md).

## 11. Metrics

FAÇA → **Metrics** → confira estado da medição.

![Metrics sem métrica comercial](images/07-metrics.png)

Time saved = tempo manual menos execução/revisão/supervisão. Estimated value exige custo-hora informado. Cost inclui execução/cloud/API/IA quando houver. Real revenue = pagamento recebido. **SAVINGS ≠ REVENUE.** Não preencher números sem evidência; hoje não há métrica comercial registrada.

## 12. Backups

FAÇA → **Overview/System** → CLOUD BACKUP e último sucesso.

![System e backup](images/08-system.png)

| Proteção | Caminho/escopo |
|---|---|
| Local | D:\Servidor\Backups\BAKAI — código seguro/SQLite, teste de recuperação |
| Cloud | D:\Servidor\Backups\BAKAI\cloud — dados da aplicação/migrations, teste isolado |
| OneDrive | C:\Users\gui_b\OneDrive\BAKAI_BACKUP — cópia selecionada, confirmar upload |
| GitHub | Código/documentação; não é backup de dados de cliente |

OK = validado há menos de 36h; STALE = ausente/vencido/horário inválido; FAILED = última tentativa falhou. Checksum verifica integridade. Diário depende do MiniPC ligado/operacional e credencial válida; vencimento 24h + conferência horária pode dar aproximadamente 25h de intervalo saudável. Falhas ampliam intervalo.
Senhas Auth, MFA, sessões, segredos e arquivos originais têm recuperação separada. [Recuperação cloud](CLOUD_RECOVERY.md). Não restaurar sobre produção nem apagar versões.

## 13. Se o MiniPC desligar

Cloud e dados cloud continuam enquanto provedores estiverem saudáveis. Worker OFFLINE; jobs locais e backup diário param.
FAÇA → ligue MiniPC → confira internet → login Windows → aguarde inicialização automática → veja heartbeat/ONLINE.
Se não voltar: status local → iniciar se necessário → [recuperação worker](NEW_WORKER_RECOVERY.md). Não apagar histórico/outbox. Inicialização ocorre após login.

## 14. Se a BAKAI der problema

| Problema | O que olhar | Ação |
|---|---|---|
| Worker offline | MiniPC, energia, internet, login | Status local e iniciar se necessário |
| Dashboard fora | Internet/Cloudflare | Conferir provedor, preservar dados locais |
| Login falha | Conta ADMIN/sessão | Entrar novamente via senha pessoal |
| Job failed | Runs, mesmo identificador | Preservar evidência, investigar antes de repetir |
| Backup stale/failed | System/MiniPC/D: | Conferir destino/status; backup manual quando operacional |
| OneDrive só local | Sincronização | Confirmar arquivo remoto |

## 15. Comandos locais

Somente no MiniPC. Atalhos de manutenção apontam para scripts existentes; abrir pasta não executa scripts.

| Uso | Caminho real |
|---|---|
| Iniciar | C:\BAKAI\bakai\scripts\start_bakai.cmd |
| Parar — interrompe operação local | C:\BAKAI\bakai\scripts\stop_bakai.cmd |
| Status | C:\BAKAI\bakai\scripts\status_bakai.cmd |
| Backup local | C:\BAKAI\bakai\scripts\Backup-BAKAI.ps1 |
| Backup cloud | C:\BAKAI\bakai\scripts\Backup-Cloud.ps1 |

Testes: execute na pasta C:\BAKAI\bakai:

```text
C:\BAKAI\runtime\python-3.13.16\python.exe -m unittest discover -s tests -v
```

Não usar stop para conferir status. Backups abrem terminal e levam alguns segundos; versões são preservadas.

## 16. Segurança

Não enviar senha/token ao chat; não colocar .env no Git; não abrir portas; não usar dado real sem autorização; WorkingSP precisa de cópia anonimizada e finalidade/retenção. Atalhos não incluem arquivos de credenciais. Não compartilhar backup privado como documento público.

## 17. Como a BAKAI ganha dinheiro

Process Check → Pilot → Build → Care são etapas possíveis conforme evidência. Hoje uma porta de entrada: Process Check.
Problema real → automação → tempo economizado após revisão → valor → proposta aceita → cliente pagando.
[Proposta atual](FIRST_COMMERCIAL_PROPOSAL.md): preços hipotéticos; zero pagamentos, economia real não comprovada. IA só quando tarefa real justificar.

## 18. Estado atual

| Marco | Estado |
|---|---|
| Technical MVP | PASS técnico |
| Cloud MVP | PASS técnico |
| Backup/Recovery | PASS dados da aplicação; Auth/segredos/arquivos separados |
| Real Pilot | PENDING |
| Paying Customer | 0 |
| Real Revenue | R$0 |

Celular físico e upload OneDrive aguardam confirmação. Supabase Free confirmado; planos Cloudflare/GitHub não plenamente verificados. Telas são registros de 07/10/2026; conferir estado vivo no painel. Core congelado.

## 19. Próximo objetivo

**WORKINGSP REAL PILOT.** Precisamos: rotina, arquivo anonimizado, autorização, tempo manual MEASURED/ESTIMATED e regras.
[Mensagem curta](../working-sp/MENSAGEM_COLETA.md). Sem os cinco dados, aguardar responsável ou confirmar [segundo laboratório](SECOND_PILOT_CANDIDATE.md); não inventar case, ROI ou cliente.

Extensão local Supreme 1.1: [manual do Mobile privado e IA](BAKAI_SUPREME_1_1.md). Career Engine continua local, separado dos dados cloud. Celular físico e instalação PWA ainda exigem validação no aparelho; desktop responsivo não comprova esse teste.
