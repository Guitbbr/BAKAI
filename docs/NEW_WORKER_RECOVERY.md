# Substituir MiniPC — BAKAI-WORKER-02

Procedimento reproduzível para substituição, não expansão para múltiplos workers. A cloud atual aceita um worker_id e um token de cada vez. O identificador técnico da tarefa Windows pode permanecer BAKAI-Worker-01; ele não define a identidade cloud.

## Pré-requisitos

Windows, acesso autorizado ao repositório privado e contas dos provedores, internet HTTPS de saída, armazenamento local. Não abrir portas no roteador. Git/Node/Wrangler só são necessários para preparação/publicação; o runtime do worker usa Python padrão independente de Codex. Se não houver unidade D:, configurar destinos de backup existentes em disco local adequado.

## Passos

1. Confirmar perda/isolamento do worker antigo. Painel/SQL/histórico continuam na cloud; worker antigo fica OFFLINE. Preservar seus registros. Não reutilizar o token se a máquina puder ter sido comprometida.
2. Clonar Guitbbr/BAKAI em C:\BAKAI\bakai na máquina nova, usando acesso GitHub autorizado. Não copiar pastas .secrets, SQLite ou arquivos de clientes sem autorização própria.
3. Instalar runtime Python independente oficial e confirmar versão compatível. A instalação atual usa 3.13.16; usar o pacote oficial, verificar integridade e configurar o caminho. Biblioteca padrão, sem pip. Criar config/local.json privado com python/pythonw, bind 127.0.0.1, port 8765, test_data_only true e backup_destination absoluto. Atualizar config/cloud-backup.json se o destino cloud backup não tiver D:.
4. Rodar os testes com o runtime escolhido: `-m unittest discover -s tests`. Para Python embutido, configurar python313._pth com biblioteca padrão, caminho absoluto C:\BAKAI\bakai e import site. O caminho do checkout precisa estar acessível a python/pythonw.
5. Gerar novo token aleatório de 32 bytes (64 caracteres hexadecimais) localmente, sem imprimir/enviar ao chat. Criar config/cloud.local.json privado com enabled=true, URL publicada, worker_id=BAKAI-WORKER-02, token novo e poll_seconds=15. O worker recebe apenas esse token scoped, nunca service role ou PAT Supabase.
6. Na configuração de deploy Cloudflare, alterar WORKER_ID para BAKAI-WORKER-02; atualizar WORKER_TOKEN por secret storage e publicar. Isso invalida o worker antigo. ADMIN e service key continuam secrets/configuração de servidor, sem copiá-los para o worker. Não alterar contas ou plano.
7. Se essa máquina assumirá o backup cloud diário, fazer o login oficial Supabase CLI sob o mesmo usuário Windows que executará a tarefa. O backup usa a credencial do cofre desse usuário e não depende da CLI em execução. Não copiar a credencial Windows da máquina perdida; autenticar novamente.
8. Registrar scripts/Register-Startup.ps1 uma única vez na máquina nova. Se uma tarefa já existir, o script recusa substituição automática. Inicialização é após login Windows; antes do login não comprovado. Atualizar manifesto de fonte durante a preparação e criar backup local validado.
9. Confirmar BAKAI-WORKER-02 ONLINE, hostname novo e heartbeat; o 01 permanece OFFLINE no histórico. Rodar HEALTH_REPORT e DATA_CHECK DEMO. HEALTH_REPORT deve identificar 02, não um worker hardcoded antigo.
10. Validar backup cloud e restauração isolada; registrar hash, horário e responsável. Só então retomar piloto autorizado.

## Evidência e limite do ensaio

Work 6.0: perda foi simulada interrompendo os processos BAKAI, sem desligar/destruir o MiniPC. Cloud/histórico permaneceram e o worker ficou OFFLINE; serviços restaurados depois. Testes isolados cobrem rejeição do worker aposentado e identidade HEALTH_REPORT do 02. Máquina física nova, perda elétrica real e instalação de runtime em segundo Windows não foram executadas; resultado é DOCUMENTED/TESTABLE, não recuperação física comprovada.

Reinstalar Python e autenticar nos provedores depende de acesso a contas e internet. Não prometer que GitHub recupera segredos, dados privados locais ou senhas Auth. Cloud backup protege dados da aplicação até o último arquivo validado disponível, com as limitações de CLOUD_RECOVERY.md.
