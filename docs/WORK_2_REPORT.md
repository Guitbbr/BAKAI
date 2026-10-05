> Registro histórico Work 2.0. Estado atual em WORK_2_1_REPORT.md e HOST_SETUP.md.

# BAKAI Work 2.0 — resultado
Software executável em C:/BAKAI/bakai, mantendo repo fora do OneDrive. Dashboard http://127.0.0.1:8765. Pipeline CSV fictício → job → worker → relatório → histórico testado por API e navegador.
Implementados: Host Agent JSON, SQLiteQueue, worker, CSV File Inspector, dashboard com seis telas, backup/restauração, watchdog, Task Scheduler login e Computer Assist read-only. Modelos grandes e stacks pesadas não instalados.
Apps instalados portable: Everything 1.4.1.1032 e GitHub CLI 2.102.0; downloads oficiais/checksums verificados. Sem autenticação externa. Everything sem índice global/serviço habilitado; busca de workspace já disponível por script.
Performance: antes snapshot CPU 61%, RAM 56,8%; depois média de cinco amostras CPU 32%, RAM 53%. Desktop/Codex ativos: NÃO são benchmarks controlados de idle nem prova de melhoria. Três processos BAKAI observados em aproximadamente 70,5 MiB de RAM conjunta (25,14 + 17,27 + 28,10 MiB), variável conforme requisições. Medição detalhada em data/performance.json, fora do Git.
Worker interrompido deliberadamente após identificação pelo comando BAKAI; watchdog reiniciou com novo PID. Jobs permaneceram no SQLite. Supervisor ONLINE, porta apenas 127.0.0.1. Logs rotacionados e host report diário ativo.
Task BAKAI-Worker-01 inicia no login de gui_b. Partida pelo Agendador testada; reboot real e funcionamento antes de login não testados/suportados. Dependência explícita dos runtimes Codex ainda é risco operacional.
Backup local/restauração testados: hashes, SQLite e execução do source restaurado. OneDrive source_only versionado criado; chegada à nuvem não verificada. Retenção em safe mode sem exclusão. Estado operacional/objetos offsite completos continuam pendentes.
Cloud: protocolos e templates prontos; API cloud/adaptadores reais, conta GitHub privada, Cloudflare e Supabase não criados. Nenhum pagamento ou integração financeira.
WorkingSP: dados reais/processo não disponíveis, sem fluxo inventado. Automação é componente reutilizável, não produto final validado nem cliente pagante.
Próxima ação de maior valor: Guilherme testa Files com demo e observa relatório; depois responsável WorkingSP fornece exportação anonimizada e valida regras/tempo. Para cloud/remote, intervenção específica de login/escopo quando solicitado, sem bloquear desenvolvimento local.
Histórico Git contém checkpoint e commits separados de host/fila, worker/inspector, dashboard, backup/watchdog, correções e documentação. `git log --oneline` fornece hashes reais.

Verificação final: 11 testes aprovados; quatro jobs fictícios SUCCEEDED no histórico do dashboard; POST sem Origin/token rejeitado com HTTP 403. Backup automático do Agendador 014040_568703: 47 arquivos verificados, SQLite íntegro, três jobs restaurados e smoke test do source restaurado aprovado. Worker/watchdog ONLINE, interface 127.0.0.1 confirmada. Evidência visual em data/dashboard-work2.png (fora do Git).
