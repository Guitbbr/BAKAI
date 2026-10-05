# BAKAI Automation Studio
Fundação e descoberta inicial — 05/10/2026. Cloud-first, worker-optional, device-independent.
Work 2.0: software local executável com worker, fila SQLite, File Inspector CSV, dashboard, host agent, watchdog e backup/restauração. Nenhum serviço cloud ou integração WorkingSP foi criado.
Leia docs/NEXT_ACTIONS.md, docs/SYSTEM_AUDIT.md e working-sp/AS_IS.md.
Originais preservados. Informações comerciais ainda são hipóteses. Não há clientes pagantes confirmados.

## Usar agora
Abra http://127.0.0.1:8765 neste MiniPC. Em Files, clique Usar CSV de demonstração e Inspecionar CSV; o relatório aparece após processamento. Jobs guarda o histórico real. Overview mostra worker, RAM, disco e backup.
Use somente dados fictícios. CSV suporta UTF-8/BOM e fallback CP1252, delimitadores vírgula/ponto e vírgula/tab/pipe. Configure nomes reais das colunas; esquema padrão é o da demonstração. Datas AAAA-MM-DD, números sem separador de milhares ambíguo.
BAKAI-Worker-01 no Agendador inicia após login de gui_b, sem admin. Não inicia antes de login. Para iniciar manualmente: scripts/Start-BAKAI.ps1. O supervisor impede instâncias duplicadas.
Scripts: Backup-BAKAI.ps1, Computer-Assist.ps1, Search-Files.ps1. Consulte docs/HOST_SETUP.md para operação, parada e limitações.
Testes: Python configurado em config/local.json, `-m unittest discover -s tests -v` no diretório do projeto. Não há dependências pip.
