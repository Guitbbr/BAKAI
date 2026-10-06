# Credencial ADMIN — cuidado simples

A senha existe somente no arquivo privado local C:\BAKAI\bakai\.secrets\admin-login.json. Ele é ignorado pelo Git, excluído dos backups de fonte e possui permissão limitada ao usuário MINIPC\\gui_b e SYSTEM. Não imprimir senha, copiar automaticamente para clipboard, inserir em logs, enviar ao chat ou guardar em documento público.

Guilherme pode abrir esse arquivo localmente, cadastrar manualmente o acesso à URL BAKAI no seu gerenciador pessoal e salvar e-mail/senha ali. Não enviar a credencial ao responsável WorkingSP. A sessão do painel fica em memória; recarregar exige login novamente.

Se o projeto Supabase desaparecer, esse arquivo não restaura o usuário Auth. Recriar ADMIN, definir nova senha, remapear UUID e atualizar o deploy conforme CLOUD_RECOVERY.md. Se houver suspeita de exposição, rotacionar a senha pela ferramenta oficial e revisar sessões; não publicar o novo valor.

Work 6.0 faz conferência seletiva de logs da própria aplicação com comparação de valores, mostrando somente PASS/FAIL e nomes dos arquivos. Não é auditoria universal de todos os arquivos pessoais do Windows.
