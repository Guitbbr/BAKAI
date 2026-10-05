# Backup e recuperação
Destino local preparado: D:/Servidor/Backups/BAKAI. Nenhum arquivo anterior alterado. Diretório vazio não constitui backup.
Cloud source of truth (pendente) + Git privado (pendente) + backup local + cópia offsite criptografada independente. OneDrive local/sync não comprova backup offsite nem restauração; autenticação e upload não executados.
Proposta: export Postgres e objetos diário em uso real, bundle Git após marcos, versões diárias 14 dias e semanais 8 semanas, sujeito ao volume. Meta RPO 24h/RTO 4h, não validada. Credenciais/chaves recuperáveis fora do repositório.
Teste obrigatório antes de operação: restaurar em ambiente separado, validar contagens/integridade/objetos/permissões e reexecutar caso de teste. Rever mensalmente. Não sobrescrever produção na restauração.
USB D: 320 GB totais e aproximadamente 320 GB livres, identificado como JMicron; saúde e velocidade ainda não verificadas. Nunca depender só deste disco ou deste MiniPC.
