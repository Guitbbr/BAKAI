# Recuperação cloud — BAKAI Work 6.0

## Se o projeto Supabase desaparecer amanhã

| Classe | Estado | O que o método protege |
|---|---|---|
| SCHEMA | Recoverable | Migrations 001/002/003, tipos/colunas, relações, funções e RLS; aplicação testada em schema isolado |
| APPLICATION DATA | Recoverable até o último backup validado disponível | clients, projects, automations, jobs, runs, workers, approvals, metrics, pilots e vínculo ADMIN; contagens e hashes conferidos |
| AUTH USERS | Not recoverable from this backup | O ADMIN pode ser recriado e o vínculo UUID remapeado separadamente. Senha, sessões, MFA e hashes Auth não são exportados nem restaurados automaticamente |
| SECRETS | Separately managed | CLI no cofre Windows, secrets de servidor no Cloudflare, token scoped no arquivo privado. Após desastre, autenticar novamente/rotacionar; nenhum segredo no ZIP |
| FILES | Não cobertos pelo backup cloud | Storage tinha zero objetos no baseline. Arquivos privados locais/originais de WorkingSP precisam de backup autorizado próprio; registros de referência não recuperam o arquivo |

O arquivo protege dados da aplicação; não é um pg_dump completo de todas as extensões, Storage e Auth do Supabase. Não declarar recuperação integral de passwords ou arquivos. Lease de execução é uma credencial efêmera e é excluída; jobs RUNNING devem falhar explicitamente após restauração, sem replay automático.

## Rotina implantada

Destino primário: D:\Servidor\Backups\BAKAI\cloud. O watchdog verifica de hora em hora se passaram 24 horas desde o último sucesso. Se necessário, executa um backup e teste de restauração. Não cria serviço pago, não muda plano e não exclui versões. Requer MiniPC ligado, usuário Windows autenticado e a credencial Supabase CLI autorizada disponível no cofre desse usuário.

Exportação pela Management API oficial: um SELECT produz snapshot consistente das dez tabelas, contagens, colunas e fingerprints. O endpoint oficial database/query é Beta/experimental: mudança, revogação da credencial, quota ou indisponibilidade devem produzir FAILED, nunca sucesso fictício. Limite operacional de 16 MB por exportação; acima disso, revisar pg_dump com ferramentas oficiais antes de ampliar o escopo.

A credencial Management da CLI é usada pelo componente de backup, não passada ao Bridge/painel e não arquivada. A autorização atual é de conta; antes de ampliar para dados reais, revisar uma credencial dedicada ao projeto com permissões mínimas de leitura e do teste isolado. Isso exige autorização própria se houver nova credencial, sem pedir PAT no chat.

Cada ZIP inclui application.json, metadata.json, safe-config.json, migrations e este procedimento. Manifesto SHA-256 verifica os membros; arquivo .sha256 verifica o ZIP inteiro. Arquivo .verified.json só aparece após validar a restauração. Arquivos produzidos em tentativas que falharam são preservados, mas não devem ser escolhidos como último backup aprovado.

Validação: ler ZIP de volta → verificar checksums → criar schema PostgreSQL com nome aleatório em transação → aplicar migrations direcionadas ao schema de teste → inserir registros → comparar colunas, contagens e hashes de cada tabela → verificar dez tabelas RLS → ROLLBACK → confirmar que o schema não persistiu. Nenhuma tabela public é sobrescrita. O vínculo ADMIN do teste usa o usuário Auth já existente; isso não comprova exportação de Auth.

Estado divulgado no heartbeat e painel ADMIN: OK = último backup validado há menos de 36 horas; STALE = ausente ou com 36 horas ou mais; FAILED = última tentativa falhou, mantendo a referência ao último sucesso. O painel recalcula a idade mesmo se o worker desaparecer. Sem SMS/email/push. Contagens, horário e checksum podem aparecer; registros exportados e credenciais não vão ao painel.

## Cópia selecionada fora do disco D:

Pasta OneDrive já configurada: BAKAI_BACKUP/cloud. Enquanto só houver DEMOs, nenhum cliente/projeto/automação/piloto/métrica comercial/aprovação e nenhum objeto Storage, pode ser copiado ZIP DEMO_only, sem leases/secrets/arquivos privados. Com dados reais, o código copia apenas migrations/configuração segura/docs em source_only; exportação privada off-site depende de política autorizada. Não inferir segurança apenas pelo nome de um arquivo.

Cópia local validada por checksum/CRC não confirma upload ao OneDrive. cloud_upload_verified permanece false até conferência no serviço por Guilherme. Se MiniPC e D: forem perdidos juntos e a cópia não tiver sincronizado, o histórico exportado pode ser perdido. O watchdog verifica de hora em hora a idade mínima de 24 horas, portanto o intervalo saudável pode chegar a aproximadamente 25 horas. Esse é o RPO operacional esperado, sem garantia durante falhas. RTO ainda não medido em máquina/projeto novos.

## Verificar ou executar manualmente

1. Usar scripts/Backup-Cloud.ps1 para criar e validar uma versão; verificar saída PASS, horário, contagens e checksum.
2. Para testar um arquivo existente: runtime configurado em config/local.json, módulo bakai.cloud_backup, opção --verify CAMINHO_DO_ZIP. Isso usa destino isolado e ROLLBACK; nunca recuperação sobre produção.
3. Preferir o arquivo cujo .verified.json confirma PASS e cujo SHA-256 confere. Preservar versões anteriores.

## Recuperar em NOVO projeto vazio — procedimento de desastre

1. Interromper o worker; preservar o ZIP validado e sidecar .sha256. Não apagar o projeto saudável para ensaiar.
2. Entrar novamente na conta Supabase e criar um único projeto de substituição apenas quando o anterior estiver realmente perdido; confirmar Free antes da criação. Não criar um serviço pago ou upgrade.
3. Recriar somente o ADMIN com nova senha pessoal. Não tentar recuperar passwords a partir do backup. Anotar seu novo UUID, sem expor senha.
4. Gerar SQL, sem executá-lo: `python -m bakai.cloud_backup --prepare-recovery ZIP --admin-id UUID --output CAMINHO_PRIVADO_FORA_DO_REPO.sql`. Usar o runtime configurado, não depender de PATH. O SQL contém dados da aplicação: mantê-lo fora de Git, logs e pastas públicas.
5. Revisar e aplicar esse SQL pela API/SQL Editor oficial somente no novo projeto. Há guarda que recusa tabelas bakai_* existentes e exige ADMIN já criado. O vínculo ADMIN é remapeado; jobs RUNNING ficam FAILED e recebem histórico explícito. Não retomar execução interrompida silenciosamente.
6. Comparar contagens/resultados; revisar jobs QUEUED antes de habilitar worker. Confirmar RLS, cadastro público desativado e permissão ADMIN. Não publicar nem iniciar execução enquanto houver dúvida.
7. Atualizar SUPABASE_URL, publishable key e ADMIN_USER_ID no deploy; configurar nova service key exclusivamente como secret Cloudflare. Rotacionar token do worker e atualizar cloud.local.json. Atualizar project_ref em config/cloud-backup.json.
8. Publicar configuração, conectar worker e rodar HEALTH_REPORT/DEMO. Validar novo backup antes de encerrar o incidente.

O ensaio desta missão usou schema temporário no PostgreSQL existente, com rollback, sem segundo projeto. Recriação real de uma conta Auth/projeto desaparecido não foi executada. Para mais de um ADMIN ou novos vínculos Auth, o gerador recusa e exige revisão do mapeamento.

Fontes: [Management API query](https://supabase.com/docs/reference/api/v1-run-a-query), [backups Supabase](https://supabase.com/docs/guides/platform/backups).
