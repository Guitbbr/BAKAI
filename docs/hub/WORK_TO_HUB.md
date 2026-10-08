STATE: Reboot real e retorno automatico PASS; antes-login PARTIAL.
WHAT_CHANGED: permissao batch apenas para conta de execucao; AtStartup instalado; validador PowerShell 7 testado no Agendador.
EVIDENCE: 14 checks PASS; docs/BAKAI_SUPREME_2_1_REPORT.md; data/reboot-result.json; data/boot/service-observation.json.
DECISIONS: sem auto-login; sem SYSTEM para worker; sem senha exportada; rclone preexistente preservado.
FAILURES: primeiro validador terminou por timeout; migrado para PowerShell 7 e executado com codigo 0.
BLOCKERS: login ocorreu antes do inicio observado da tarefa; teste temporal antes-login nao comprovado.
PENDING_USER: Poco fisico; MFA BAKAI; coleta de dados WorkingSP.
NEXT_OPTIONS: uma tarefa util no Poco; segurança de login; em futuro reboot combinado medir antes-login.
