# Backup e recuperação
## Work 2.0 — implementado
Backups ZIP em D:/Servidor/Backups/BAKAI, BAKAI_backup_AAAA-MM-DD_HHMMSS_microsegundos.zip. Incluem source versionado selecionado, docs, templates, export consistente SQLite, metadata e manifest SHA256. Biblioteca SQLite backup evita cópia inconsistente de WAL aberto.
Excluem .git, node_modules, venv, cache, logs, segredos, config/local.json, entradas e relatórios de runtime. Banco guarda referências aos resultados; sem raw inputs/results o backup não restaura relatórios antigos. Para dados reais será necessário backup criptografado de objetos e teste completo antes de produção.
Supervisor gera backup na partida e a cada cerca de 24h enquanto ativo; executa restore temporário, checa hashes/SQLite e roda inspector a partir do código restaurado. Script Backup-BAKAI.ps1 também permite execução manual.
SAFE MODE: nenhuma versão antiga apagada. Meta futura: sete backups diários, ainda sem algoritmo de exclusão habilitado. Backups podem acumular; monitorar espaço e implementar retenção somente após revisão de evidências.
OneDrive pessoal descoberto no registro: C:/Users/gui_b/OneDrive; Business1 sem UserFolder, não confirma conta corporativa utilizável. Criada BAKAI_BACKUP após conferir ausência de conflito. Recebe ZIP source_only com código/docs/templates e manifest; sem banco, uploads, resultados ou segredos. Cópia local sincronizável verificada; upload e restauração a partir da nuvem não comprovados.
Backup operacional offsite completo e criptografado permanece pendente; RPO/RTO ainda não medidos. Não afirmar independência total do MiniPC neste estágio.

## Proposta inicial histórica
Destino local preparado: D:/Servidor/Backups/BAKAI. Nenhum arquivo anterior alterado. Diretório vazio não constitui backup.
Cloud source of truth (pendente) + Git privado (pendente) + backup local + cópia offsite criptografada independente. OneDrive local/sync não comprova backup offsite nem restauração; autenticação e upload não executados.
Proposta: export Postgres e objetos diário em uso real, bundle Git após marcos, versões diárias 14 dias e semanais 8 semanas, sujeito ao volume. Meta RPO 24h/RTO 4h, não validada. Credenciais/chaves recuperáveis fora do repositório.
Teste obrigatório antes de operação: restaurar em ambiente separado, validar contagens/integridade/objetos/permissões e reexecutar caso de teste. Rever mensalmente. Não sobrescrever produção na restauração.
USB D: 320 GB totais e aproximadamente 320 GB livres, identificado como JMicron; saúde e velocidade ainda não verificadas. Nunca depender só deste disco ou deste MiniPC.
