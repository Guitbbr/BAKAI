# BAKAI Supreme 2.1 — relatório incremental
Data: 2026-10-08. Sem reconstrução do core.
STATE: Execution Loop PASS; AtStartup instalado; reboot real e retorno automatico PASS. Comprovacao temporal antes do login PARTIAL.

## PRIVATE LIFE
PASS: Mobile localhost 8792, HTTPS privado Tailscale; nenhum arquivo pessoal, SQLite, Ollama, shell ou API Worker publicado. Dados/request/result LIFE permanecem locais.

## PUBLIC STUDIO
PASS para separação arquitetural e painel cloud existente: https://bakai-control-plane.bakai-guitbbr.workers.dev/ . Auth/admin atual preservado. Não é portal multi-cliente pronto. Domínio estratégico usebakai.com e social @bakai registrados como preferência, sem compra nem verificação de disponibilidade.

## TAILSCALE
PASS: serviço Windows Running/Automatic, Serve 8443 tailnet-only. Proxies antigos 8788/8791 preservados. Nenhum Funnel nem porta de roteador criada. Exit Node não requerido.

## MAGICDNS
PASS: MiniPC minipc.tail8b01f6.ts.net; endereço humano LIFE https://minipc.tail8b01f6.ts.net:8443/ . HTTPS privado respondeu e permitiu Health Check com origem/CSRF.

## POCO
TAILNET_TRANSPORT PASS: poco-x6-pro-5g respondeu pong, 202 ms, IP diagnóstico 100.95.95.16. POCO_PHYSICAL PENDING: não afirmar toque real/instalação PWA no telefone por um ping do MiniPC.

## HOME WORKER
PASS: BAKAI-WORKER-01 consome fabric_jobs no mesmo SQLite e executa o loop novo. Capabilities publicadas em registro local; heartbeat outbound preserva tipos cloud fixos e anuncia metadados da fabric. Credencial cloud Home separada já existente; nenhum token Heavy compartilhado.

## AUTO START
INSTALLED: tarefa principal BAKAI-Worker-01 Running, gatilho AtStartup com atraso 30s, LogonType Password, RunLevel Limited, sem auto-login. Instalacao confirmada pelo recibo e pela tarefa real em 2026-10-08. Probe desassistido PASS: SQLite, HTTPS cloud, bridge e credencial de backup; codigo 0. SeBatchLogonRight adicionado somente ao SID da conta de execucao apos diagnostico 4625/0xC000015B. Senha entregue ao Agendador Windows, sem exportacao pelo BAKAI. Reboot real e retorno automatico PASS; correlacao antes do login PARTIAL.

## POWER RECOVERY
PENDING físico/BIOS: docs/POWER_RECOVERY.md. BIOS AMI JTKT001 identificado; S3/hibernação disponíveis. WakeOnMagicPacket/Pattern habilitados no driver Wi-Fi não comprovam partida após perda de energia/S5. AC Restore/RTC não confirmados nem alterados. Reboot real concluido com recuperacao automatica PASS; prova anterior ao login continua PARTIAL. Observação automática de componentes/session/uptime preparada, sem falso PASS de boot manual.

## CLOUD WORKER
REAL: Cloudflare API/coordenação/control plane e Supabase persistente independem do processo MiniPC. Não implementamos um consumidor genérico cloud para notas LIFE nem scheduler cloud novo. LIGHTWEIGHT API atual segue funcionando. Teste de indisponibilidade controlada dos processos locais: cloud HTTP 200, zero processos BAKAI locais. Não equivale a corte físico de energia ou SLA de uptime 24/7.

## HEAVY WORKER
PREPARED: BAKAI-WORKER-HEAVY-01 com capacidades previstas, NOT ENROLLED, credencial individual pendente. Roteador testado retorna WAITING_FOR_HEAVY_WORKER; CLOUD_FALLBACK_AVAILABLE só com autorização explícita e sem fallback automático.

## ALIENWARE
PENDING enrollment; não acessado, não instalado, não obrigatório. Nenhum modelo grande, agente coding, serviço ou workload colocado nele.

## EXECUTION LOOP
PASS: INPUT → INTENT → MODULE → RISK → CAPABILITY → HOME WORKER → EXECUTE → VERIFY → PROOF → RESULT.
Fabric table durável, claim atômico, regras allowlist, validação estrita de payload, modo reavaliado, jobs interrompidos FAILED sem repetir side effect automaticamente. Worker heartbeat continua durante chamadas longas. DONE exige método de verificação positivo.

## ASK BAKAI
Executáveis: STATUS, HEALTH_CHECK, CREATE_NOTE, CREATE_TASK, UPDATE_PROJECT (apenas next_action), SUMMARIZE local, CLASSIFY determinístico, DATA_CHECK_DEMO fixo.
RESEARCH e CAREER_RESEARCH reconhecidos: WAITING_FOR_CAPABILITY. Pesquisa nova runtime ainda não configurada; exemplo “encontre três vagas” não produz três resultados falsos. Nenhuma URL livre ou shell executado.
Exemplos: “BAKAI, status”; “crie nota: texto”; “crie tarefa: texto”; “atualize projeto: próxima ação”; “resuma: texto”; “classifique: texto”. Módulo escolhido no Mobile define destino.

## PROOF OF WORK
PASS: request, route/capability, worker, start/finish, result, verification, evidence/hashes, errors e rollback aplicável. Pedido fictício CREATE_NOTE id 7fab95539639484aa32fee770fc80cc7 terminou DONE, read-back conteúdo/domínio PASS, screenshot docs/images/14-supreme21-execution-demo.jpg. Health Check real pelo HTTPS id aee517150512476a813a250864f9cdda terminou DONE/PASS.
DONE em Health significa relatório produzido, não que todo serviço esteja saudável. DONE em IA verifica estrutura/transporte, não fatos do rascunho. Hash não é assinatura independente.

## AUTONOMY
Matriz Supreme 2 preservada. Safe/audit local permitido; alto risco não vira executor por uma aprovação de inbox. RUN/PAUSE/SAFE_MODE controlam novo loop; leitura essencial permitida, mutação/IA bloqueada conforme regra. Jobs antigos do core não cancelados.

## SECURITY
Payload não aceita shell/PowerShell/CMD/Python/path livre/URL executor/owner override. User/domain derivados do servidor; admin privado Tailscale + origem/CSRF. Registry/inbox/jobs levam owner/client/permissions/location/retention. nenhuma nota pessoal foi enviada à cloud. Nenhuma credencial em Git/relatório/screenshot.

## FAILOVER
PASS teste de processo: cloud sobreviveu à pausa completa dos processos BAKAI locais, depois retomados. Local queue durável mostra WAITING_FOR_WORKER quando heartbeat fabric vence; research aguarda capability. Heavy offline preparado, sem fallback pago silencioso. Cloud demos continuam em fila/lease existentes se Home indisponível; execução cloud genérica ainda não implementada.

## DOMAIN SEPARATION
Local LIFE/STUDIO/SYSTEM possuem metadados e proprietário. Admin único vê ambos. Cloud atual é ADMIN-only/RLS, sem clientes autenticados nem políticas client A/B novas. Preparação tenant_id/client_id/least privilege em HYBRID_EXECUTION_FABRIC.md; não declarar multi-tenant production ready. Antes de clientes, exigir autorização por tenant no servidor e testes de isolamento, sem sincronizar LIFE.

## REAL REVENUE
R$0 no registro de receita comprovada; nenhuma receita/invoice/pagamento inventado. WorkingSP permanece PENDING REAL DATA. Savings não é receita.

## ACCOUNT ACCESS — solicitação adicional do proprietário
PASS login principal existente validado e senha existente preservada, sem reset. Arquivo de senha LOCAL sob data/access, fora do OneDrive, com ACL proprietário/SYSTEM; Desktop contém apenas atalho. Senha nunca inserida no relatório/Git.
A primeira senha proposta na pasta OneDrive foi substituída antes de ativação e não foi usada. A cópia definitiva contém a credencial existente validada. Cadastro público desabilitado preservado; e-mail secundário não vinculado e 2FA BAKAI ainda PENDING. 2FA Proton não transfere para Supabase Auth. Detalhes privados em data/mobile/AUTH_SETUP_PENDING.json.

## WHAT WE REFUSED TO BUILD
CristãoCoringa automation, LMS, migração Liberty Eye, portal cliente, billing, Android nativo, Hermes, swarm, shell livre, grandes modelos, novos serviços pesados, compra de domínio e manutenção coding autônoma.

## NEXT THREE OPTIONS
1. Em um futuro reboot combinado, aguardar na tela de login para medir o funcionamento anterior ao login.
2. Validar pedido/Proof no Poco.
3. Configurar MFA próprio do BAKAI e política de segundo e-mail, sem afetar a conta existente.

## ASTER_HANDSHAKE
STATE: Execution Loop e recuperacao apos reboot PASS; prova antes-login PARTIAL.
DECISION: Home Worker atual executa intents seguros; LIFE privado e Studio cloud separados.
EVIDENCE: job + screenshot + 112 testes Python + 12 cloud + prova de failover.
BLOCKER: correlacao antes do login; live research e Heavy nao configurados.
QUESTION_FOR_HUB: validar boot primeiro e depois uma tarefa útil no Poco?

## Evidence files
- data/mobile/FABRIC_REAL_HEALTH_PROOF.json
- data/mobile/FABRIC_FAILOVER.json
- data/mobile/SUPREME_2_1_VERIFICATION.json (backup/restore final)
- data/boot/probe.json, eventual install-receipt.json e service-observation.json
- tests/test_fabric.py e testes de segurança Mobile/core/cloud preservados.

## Reboot real — resultado incremental de 2026-10-08
PASS: Windows reiniciou as 01:24:38 America/Sao_Paulo. Tarefa principal iniciou automaticamente as 01:25:20, Password/Limited/AtStartup; watchdog e filhos em sessao de servico, sem partida manual. Worker, watchdog, bridge, scheduler, API, dashboard, Mobile, SQLite, historico, runtime independente, arquivos privados e backup_config passaram nos 14 checks; errors=[]. HTTPS privado respondeu 200.

PARTIAL antes-login: login interativo ocorreu as 01:25:01, antes do inicio observado da tarefa (01:25:20) e da observacao session 0 (01:26:22). Este reboot prova AtStartup e recuperacao automatica, mas nao prova operacao anterior ao login. Nao equivale a teste de perda fisica de energia/BIOS. Sem novo reboot automatico nesta rodada.

Confiabilidade do validador: primeira tentativa automatica terminou por limite de tempo (0x41306); verificacao posterior passou. Tarefa BAKAI-Reboot-Verify atualizada para PowerShell 7 e testada pelo proprio Agendador: LastTaskResult=0, 14 checks PASS. Nenhuma nova senha solicitada.

Janela observada: rclone WebDAV preexistente, loopback 127.0.0.1:8790, separado do BAKAI. Sem mudanca de credenciais, exposicao ou configuracao desse servico; minimizar a janela preserva a execucao.

Preservacao: commit 059331e enviado ao GitHub PRIVATE; backup 192 arquivos/5 jobs e prova fabric verificados; 161 arquivos em recovery privado local com ACL usuario/SYSTEM; 57 arquivos privados/configs conferidos por hash apos reboot. Credencial do Agendador nao exportada. Evidencias privadas: data/reboot-result.json e data/boot/service-observation.json.

### Atualizacao de diagnostico do instalador
Registro S4U da tarefa de teste retornou E_ACCESSDENIED (0x80070005) na janela do usuario. Tarefa principal confirmada Running/Interactive; nao foi substituida. Instalador agora resolve a conta Windows completa e grava install-failure.json em caso de recusa. Sintaxe PowerShell PASS; nova execucao administrativa PENDING USER. Nenhuma permissao global alterada; reboot permanece pendente ate validacao real.


Diagnostico confirmado: instalador elevado em conta administradora distinta da conta de execucao vinculada a MicrosoftAccount; registro S4U recusado novamente. Adicionado modo explicito -PasswordLogon: entrada oculta local, credencial entregue somente ao Agendador, nenhuma senha em arquivos BAKAI; runtime limitado e probe obrigatorio mantidos. Sintaxe PASS. Instalacao e reboot continuam PENDING ate teste real.

Atualizacao 2026-10-08: causa comprovada por evento Security 4625 (tipo 4, 0xC000015B): faltava SeBatchLogonRight na conta de execucao. Direito adicionado somente ao SID existente, antes=[], depois=[SeBatchLogonRight]. Teste desassistido Password concluiu codigo 0 as 01:12:42 America/Sao_Paulo; SQLite, HTTPS cloud, bridge config e credencial de backup PASS, errors=[]. Tarefa principal ainda Running/Interactive; instalacao final AtStartup e boot real PENDING. Provas privadas em data/boot, sem senha exportada.
