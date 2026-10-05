# Próximo passo cloud
Código local funcional, contratos Python, protótipo de schema Postgres com RLS fail-closed e exemplo Wrangler em cloud/. Nenhum adaptador Supabase/Postgres nem API TypeScript cloud implementados. GitHub CLI preparada, não autenticada.
Guilherme realiza login e autoriza criação GitHub privado/Cloudflare/Supabase; não enviar chaves no chat. Não publicar o protótipo HTTP padrão, nem usar túnel para contornar ausência de autenticação de produção.
Implementar API de produção autenticada, ownership/RLS, storage protegido, fila com claim/lease, export/restauração e migração. Depois worker usa HTTPS de saída e credencial com escopo; cloud vira fonte operacional de verdade.
Primeiro obter evidência do processo WorkingSP. CSV Inspector já é peça reutilizável; não presumir conciliação ou fluxo financeiro.
