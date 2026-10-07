# BAKAI — operação em uma página

Abra a pasta **BAKAI** na Área de Trabalho → **01 - ABRIR BAKAI CLOUD**. Para imagens de cada passo: [Guia Visual](BAKAI_GUIA_VISUAL.md) ou [HTML local](BAKAI_GUIA_VISUAL.html).

1. **Abrir a cloud:** https://bakai-control-plane.bakai-guitbbr.workers.dev/ . Entre com seu ADMIN pessoal; cadastro público desativado. Credencial no seu gerenciador pessoal, nunca no chat.
2. **Ver se o MiniPC funciona:** Overview → worker ONLINE e heartbeat recente. Workers mostra hostname MINIPC. Atualização a cada 30 segundos; sem contato por 30 segundos, aparece OFFLINE.
3. **Rodar Health Check:** Jobs → DEMO: HEALTH_REPORT → aguarde SUCCEEDED → Runs para ver resultado. DATA_CHECK disponível no painel ainda usa apenas CSV sintético.
4. **Conferir jobs:** QUEUED = aguardando; RUNNING = executando; SUCCEEDED = concluído; FAILED = revisar falha. Veja horário e resultado em Runs. DEMO não comprova valor comercial.
5. **Conferir backup:** Overview/System → CLOUD BACKUP OK, último sucesso e contagens. STALE = ausente/36 horas ou mais; FAILED = última tentativa falhou. No MiniPC, scripts/Backup-Cloud.ps1 cria versão e testa restauração isolada. ZIP aprovado tem .sha256 e .verified.json em D:\Servidor\Backups\BAKAI\cloud. Cópia OneDrive local não comprova upload remoto. Senhas e arquivos privados são tratados separadamente.
6. **Se o worker ficar OFFLINE:** conferir energia, internet e login Windows; usar scripts/status_bakai.cmd e start_bakai.cmd. A tarefa inicia após login, não antes. Se não voltar, preservar banco/outbox/backups e consultar NEW_WORKER_RECOVERY.md. Não abrir porta no roteador nem apagar históricos.
