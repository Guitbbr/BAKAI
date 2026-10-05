# Reboot real — PENDING USER
Reboot NÃO realizado. Esta sessão e outros trabalhos poderiam ser interrompidos. O prompt Work 2.1 exige autorização quando há risco de interromper trabalho aberto.
Preparação: commit/checkpoint, backup e restore antes do reboot; data/reboot-baseline.json registra boot anterior, IDs de jobs e saúde. Antes de autorizar, Guilherme salva/fecha trabalhos importantes e confirma janela.
Após reiniciar e fazer login de gui_b: executar scripts/validate_reboot.ps1 via Windows PowerShell RemoteSigned no processo. Script verifica que LastBootUpTime mudou, worker/watchdog/API online, dashboard responde por API, jobs anteriores persistem e backup/config continuam presentes. Produz data/reboot-result.json.
Se boot não mudou, retorna PENDING USER; não inventar PASS pelo mero reinício da tarefa. Runtime/task foram testados sem reboot real. Operação antes de login continua fora do escopo da tarefa interativa.
Próxima ação requerida: autorização explícita de reboot após salvar trabalho. Nenhum comando Restart-Computer foi executado ou agendado.

Work4: nenhuma autorização explícita recebida. PENDING USER. Antes de reiniciar, salvar trabalho aberto, Git limpo, snapshot restaurado e baseline atual com timestamp/jobs. Após login, registrar horário do login e do primeiro status saudável para calcular latência; o validador atual não mede sozinho essa latência. Partida após login não comprova operação antes do login ou estabilidade24/7. Não agendado reboot nesta rodada.
