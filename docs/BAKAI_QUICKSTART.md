# BAKAI — guia rápido

**Abrir na internet:** https://bakai-control-plane.bakai-guitbbr.workers.dev/ . ADMIN: ecosdovento@proton.me. Senha somente no arquivo privado local C:\BAKAI\bakai\.secrets\admin-login.json. Guarde-a no seu gerenciador pessoal; nunca no chat. Cadastro público desativado.

**Saber se funciona:** Overview deve mostrar BAKAI-WORKER-01 ONLINE e heartbeat recente. Workers mostra MINIPC e último contato. OFFLINE após 30 segundos sem contato; painel atualiza a cada 30 segundos.

**Health check:** Jobs → DEMO: HEALTH_REPORT → aguarde SUCCEEDED → Runs. DEMO: DATA_CHECK usa somente CSV sintético. Duração é tempo de execução, separado da espera na fila.

**Erros:** OFFLINE = falta de contato; FAILED = falha do job; erro de conexão/sessão = conferir internet ou entrar novamente. Recarregar pede login, preservando histórico. Não apague SQLite/outbox/backups.

**MiniPC:** scripts/start_bakai.cmd, stop_bakai.cmd e status_bakai.cmd controlam esta instalação. Tarefa Windows inicia depois do login; funcionamento antes do login não comprovado. Local: http://127.0.0.1:8765/ . Sem portas públicas no roteador.

**Backup:** scripts/Backup-BAKAI.ps1 cria arquivo em D:\Servidor\Backups\BAKAI e verifica restauração temporária. Fonte/configuração segura/SQLite incluídos; secrets e arquivos privados brutos excluídos. Migrations recuperam estrutura cloud; recuperação completa do banco/Auth ainda exige operação própria. OneDrive de fonte não comprova upload remoto.

**Custo/piloto:** meta adicional R$0/mês nas quotas Free; Supabase Free confirmado. Confira Workers Free no Cloudflare, pois Billing não estava acessível. Não aceite upgrade. WorkingSP PENDING REAL DATA; roteiro de cinco dados em working-sp/COLETA_CURTA.md.
