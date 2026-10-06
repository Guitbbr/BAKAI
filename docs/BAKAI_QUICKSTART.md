# BAKAI — guia rápido

**Como saber se funciona:** no MiniPC, abra http://127.0.0.1:8765/ e confira worker ONLINE. A conexão cloud será confirmada separadamente, após a publicação.

**Como iniciar/parar:** use scripts/start_bakai.cmd ou scripts/stop_bakai.cmd. Eles controlam somente esta instalação BAKAI.

**Como consultar:** use scripts/status_bakai.cmd. Se aparecer OFFLINE, confira internet, login Windows e início da aplicação. A tarefa atual inicia depois do login.

**Como abrir a cloud:** URL ainda PENDING DEPLOY. O login será ADMIN ONLY; nenhum cadastro de cliente está liberado. Não confunda localhost com acesso pelo celular fora do MiniPC.

**Como ver o worker:** após publicação, abra Workers e procure BAKAI-WORKER-01, estado e último contato. Sem contato recente, a cloud mostra OFFLINE.

**Como rodar health check:** após publicação, em Jobs, clique DEMO: HEALTH_REPORT. Aguarde SUCCEEDED e consulte Runs. DATA_CHECK usa apenas a demonstração sintética preparada; WorkingSP continua PENDING REAL DATA.

**Como verificar backup:** execute scripts/Backup-BAKAI.ps1. Só considere PASS se a restauração temporária confirmar integridade e smoke test. Fonte no OneDrive não prova upload e não contém todos os arquivos privados.

**Como identificar erro:** worker OFFLINE indica ausência de contato; FAILED indica falha do job; erro de nuvem/sessão exige conferir conexão ou novo login. Não apague banco, outbox ou backups. Consulte OPERATIONS_RUNBOOK.md.

**Custo:** objetivo de novo custo recorrente R$0 em planos Free; limites e plano da conta precisam ser conferidos. Não aceitar upgrade, cartão, domínio ou add-on pago.
