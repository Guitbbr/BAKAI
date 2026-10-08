# Power recovery — MiniPC — 2026-10-08
## Observado
BIOS American Megatrends International, LLC., versão JTKT001, data reportada 2022-04-12. Não foi alterada.
Windows informa S3 e hibernação disponíveis; S0/Modern Standby indisponível. Inicialização rápida desabilitada pela política atual.
O adaptador Wi-Fi anuncia WakeOnMagicPacket e WakeOnPattern habilitados. Isso NÃO prova wake a partir de desligamento nem recuperação após queda de energia. Não houve teste físico.
Tailscale Windows service: Automatic/Running. Poco respondeu ao nome MagicDNS, sem exigir Exit Node. Serve 8443 restrito à tailnet; nenhum Funnel/porta de roteador habilitado nesta missão.

## Ação manual de firmware
Na próxima oportunidade presencial/segura, entrar no BIOS e verificar as opções efetivamente disponíveis:
- Restore on AC Power Loss / AC Back / Power On After Power Failure: preferir Power On para o Home Node, somente após decisão humana.
- Wake-on-LAN/PCI-E/Network: verificar compatibilidade do NIC e estado S5; Wi-Fi não substitui um teste de WOL físico.
- RTC Alarm/Resume by Alarm: verificar se o firmware oferece agendamento e se é necessário.
Os nomes acima são opções comuns a procurar, não opções confirmadas neste BIOS. Não comprar hardware nem alterar firmware automaticamente.

## Windows antes do login
Estado auditado inicialmente: BAKAI-Worker-01 = AtLogon + Interactive + Limited. Mobile era processo manual; agora é supervisionado pelo watchdog.
Instalador preparado: scripts/Install-Boot-Startup.ps1; atalho ADMIN na pasta BAKAI do Desktop.
Ele mantém o usuário runtime existente, sem RunLevel elevado, tenta S4U sem armazenar senha e exige probe de SQLite, rede HTTPS, configuração de bridge e Credential Manager do backup cloud. Exporta a tarefa anterior em data/boot/startup-before.xml.
A sessão atual passou no probe; isso não prova a conta S4U. Se a conta desassistida não passar, o instalador preserva AtLogon e pede configuração apropriada diretamente no Agendador do Windows. Nunca enviar senha Windows ao chat.
A instalação é uma ação administrativa do Windows; a sessão Work atual não é administradora. Auto-login NÃO ativado.
Referências: [Microsoft security contexts](https://learn.microsoft.com/en-us/windows/win32/taskschd/security-contexts-for-running-tasks), [Task principal](https://learn.microsoft.com/en-us/powershell/module/scheduledtasks/new-scheduledtaskprincipal). S4U tem limitações de autenticação de rede e arquivos criptografados; não assumir compatibilidade sem teste.

## Boot test obrigatório
Só reiniciar depois de Git limpo, backup com restore PASS, tarefa instalada e acesso remoto preservado. Não declarar antes-login PASS por ter apenas um trigger.
Após boot, sem iniciar BAKAI manualmente, conferir worker/watchdog/bridge/scheduler, backup e HTTPS Mobile; guardar timestamps, conta e resultado PASS/FAIL/PARTIAL em data/boot.
Também testar o ciclo completo energia volta → BIOS liga → Windows inicia → serviços → heartbeat cloud. Esse teste físico permanece PENDING.

## Recuperação
Se a instalação falhar, a tarefa antiga é preservada. Para rollback de uma instalação aplicada, administrador deve revisar e importar startup-before.xml pelo Agendador, sem apagar dados ou redefinir credenciais.
Fonte privada no Git e backups locais sobrevivem ao processo; D: e C: no mesmo MiniPC não são proteção contra perda física da máquina. OneDrive fonte-only não contém SQLite nem senhas. Runtime/modelo são reinstaláveis; credenciais precisam de cofre/recovery separado.

Caso o registro S4U seja recusado mesmo com elevacao, o instalador aceita -PasswordLogon. Digitar localmente a senha Windows da conta de execucao, nao PIN nem senha BAKAI. O Agendador recebe a credencial; o BAKAI nao grava a senha em arquivos. O teste desassistido continua obrigatorio antes de substituir a tarefa principal. Este modo nao implica login automatico do Windows.

Diagnostico real: evento 4625, logon tipo 4, status 0xC000015B; Task Scheduler erro 2147943785 (0x80070569). Preparado Boot-Allow-Batch.cmd: verifica SeDenyBatchLogonRight na conta e grupos observados, interrompe se houver negacao, adiciona apenas SeBatchLogonRight ao SID da conta de execucao quando necessario e repete o probe existente. Registro antes/depois privado em data/boot/batch-right-receipt.json. Nenhuma mudanca de grupo administrador, senha, login automatico ou politica de scripts.
