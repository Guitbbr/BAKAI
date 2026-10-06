# BAKAI — operação prática
Atualizado em 06/10/2026. O sistema local funciona; a nuvem ainda não foi publicada. Aprovação dos três serviços recebida; contas acessadas no navegador, organização Supabase BAKAI Free criada e autorização final CLI GitHub pendente.

## Se o dashboard local não abrir
Abra `http://127.0.0.1:8765/` no MiniPC. Execute `scripts/status_bakai.cmd`. Se estiver OFFLINE, execute `scripts/start_bakai.cmd` e consulte o status novamente. Evite iniciar outros processos Python manualmente. Se continuar falhando, preserve `data/logs` e o último backup; não apague o SQLite.

## Se o worker ficar OFFLINE na nuvem
Primeiro confirme que o MiniPC tem internet e que o status local está ONLINE. A nuvem considera OFFLINE depois de 30 segundos sem heartbeat. O conector cloud só inicia quando `config/cloud.local.json` existir com `enabled: true`, HTTPS e token específico do worker. O arquivo é privado e fica fora do Git e dos backups de fonte. Não use chave administrativa do Supabase no MiniPC. Depois de configurar um endpoint real validado, reinicie a aplicação pelos scripts stop/start e confira heartbeat cloud. Não reinicie o Windows para resolver um login de provedor.

## Se o backup falhar ou ficar antigo
Execute `scripts/Backup-BAKAI.ps1`. A operação cria uma nova versão e testa uma restauração temporária. Ela não exclui versões anteriores. Confira espaço em D:. O backup padrão contém código/documentação e SQLite, mas não todos os arquivos originais de clientes, credenciais ou runtime. A cópia OneDrive contém somente fonte; arquivo local sincronizável não comprova upload remoto. A recuperação completa privada anterior ao reboot permanece em D:.

## Se a nuvem estiver indisponível
Os serviços locais continuam. Jobs cloud novos aguardam; resultados pendentes ficam em `data/bridge-outbox`. Preserve arquivos `.json` e `.sent`. Não reenfileire automaticamente trabalhos com resultado incerto. Uma reserva expira em 120 segundos; a migration 003 registra FAILED e permite encerrar o envio pendente sem executar novamente. Isso ainda precisa ser confirmado no Supabase real.

## Se uma publicação falhar
Não troque chaves nem apague o banco. Volte à versão anterior do Worker no painel Cloudflare, preserve migrations e confira primeiro a autenticação e os planos. Rollback do código não desfaz migrations. Antes de mudança de schema com dados reais, exporte o banco e valide a recuperação em ambiente separado. Nenhum rollback foi executado nesta etapa.

## Operações disponíveis
Iniciar: `scripts/start_bakai.cmd`. Parar somente os processos BAKAI: `scripts/stop_bakai.cmd`. Consultar: `scripts/status_bakai.cmd`. Backup/restauração temporária: `scripts/Backup-BAKAI.ps1`. Testes: Python próprio com `-m unittest discover -s tests -v`; testes da API: `node --test cloud/tests.mjs`.

Preparar publicação: `scripts/deploy_cloud.ps1 -Preflight`. Conferir empacotamento sem publicar: `scripts/deploy_cloud.ps1 -DryRun`. Ferramentas de desenvolvimento instaladas em `C:\BAKAI\tools`; Wrangler versionado em `cloud/package-lock.json`. O runtime operacional continua sendo Python independente do Codex. O script não declara o provedor validado só porque o empacotamento passou.

## Sequência de go-live após os logins
1. Confirmar titular das contas, Free e limites disponíveis. Concluir autorização CLI do GitHub com código novo; o código anterior foi cancelado após o adiamento.
2. Repetir auditoria do código/histórico, criar BAKAI PRIVATE e enviar main. Verificar visibilidade, remote e revisão remota. Aprovação já recebida nesta conversa; não pedir novamente dentro desse escopo.
3. Criar um projeto Supabase BAKAI em São Paulo; aplicar migrations 001, 002 e 003 uma vez, nessa ordem. `cloud/schema.sql` é a concatenação de referência para projeto novo: escolher migrations ou schema, nunca ambos. Criar um usuário ADMIN real, inserir seu UUID em `bakai_users`, desativar cadastro público. Testar RLS como anônimo e usuário não admin.
4. Configurar URL/chave pública e UUID admin no backend; service key somente nos secrets Cloudflare. Gerar token worker aleatório hexadecimal de 64 caracteres e entregá-lo apenas ao conector. Publicar painel/API com Wrangler na URL gratuita `workers.dev`. Nenhum domínio comprado, cartão, upgrade ou upload real.
5. Ativar conector, testar HEALTH_REPORT e DATA_CHECK DEMO, timestamps/resultados, refresh/relogin e histórico. Testar offline/online parando somente o conector. Confirmar acesso externo em 390×844. Exportar banco cloud e testar restauração antes de declarar FIRST CUSTOMER READY.

## Configuração e substituição do MiniPC
DEV usa controlador local, token de teste e SQLite separado. CLOUD usa Supabase como estado central e Worker Cloudflare como painel/API; `config/cloud.example.json` descreve a configuração desativada. PRODUCTION-FUTURE exige privacidade/backup/isolamento revisados antes de arquivos reais e clientes. Não copiar SQLite local como se fosse banco cloud. Worker-02 pode anunciar capacidades; a migration 003 reserva somente um tipo anunciado. A API atual aceita um worker configurado; autenticação de vários workers ainda exigirá configuração própria, sem scheduler complexo.

A tarefa Windows inicia após login. Operação antes do login, ausência de energia, suspensão e disponibilidade 24h/7d ainda precisam de validação. Não habilitar login automático ou alterar credenciais Windows silenciosamente. Tailscale serve apenas à administração pessoal e não é requisito para o celular ou para clientes.
