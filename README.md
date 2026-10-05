# BAKAI Automation Studio — Work 3.0
Software local operacional em C:/BAKAI/bakai. Dashboard http://127.0.0.1:8765/.
Worker, fila SQLite, Data Check CSV, Value Meter, monitor de saúde, watchdog e backup/restauração funcionam localmente. Python 3.13.16 independente em C:/BAKAI/runtime; não exige Codex aberto, Node, Git ou PATH de desenvolvimento para execução.

## Usar agora
Abra o dashboard: Files → Usar CSV de demonstração → Inspecionar CSV. Os resultados exigem revisão humana. Demonstração e resultados reais ficam separados; economia estimada não é receita.
Iniciar/parar/status: scripts/start_bakai.cmd, scripts/stop_bakai.cmd, scripts/status_bakai.cmd. Tarefa BAKAI-Worker-01 inicia após login, sem admin; não inicia antes do login.
CSV até 2 MB e 50 mil linhas, UTF-8/BOM ou CP1252; vírgula, ponto e vírgula, tab ou pipe. XLSX permanece extensão futura.

## Estado e próximos passos
36 testes Python e cinco testes da API cloud candidata aprovados; interrupções reais de worker e servidor recuperadas. Reboot: PENDING USER. Receita R$0, clientes pagantes 0, pilotos ativos 0, candidato 1.
Leia docs/WORK_3_REPORT.md, docs/NEXT_ACTIONS.md, docs/HOST_SETUP.md e working-sp/PILOT_INTERVIEW.md. Próximo passo comercial: rotina real e amostra anonimizada autorizada, comparação humana e intenção de pagamento. Cloud preparado parcialmente, sem publicação.
Testes: runtime configurado em config/local.json, -m unittest discover -s tests -v. Biblioteca padrão, sem pip.

Pilot oferece entrevista, cópia autorizada, template e revisão. Bridge/control plane DEV funcionam por HTTP loopback; cloud candidato preparado sem deploy. Mobile testado em 390 px; acesso no celular depende da publicação segura pendente. XLSX adiado com motivo documentado.

Work4: baseline reafirmado,36 testes Python e6 cloud JS. Coleta real e login/publicação pendentes; começar por working-sp/PILOT_COLLECTION_GUIDE.md e docs/WORK_4_REPORT.md. Nenhuma evidência econômica real adicionada.
