# Control Plane Work 3.0
Candidato Cloudflare em src/index.js, dashboard admin em src/admin.js, migration inicial e seed fictício. Nada publicado ou aplicado. API /api/admin verifica usuário Supabase e ADMIN_USER_ID; worker recebe token separado limitado a heartbeat/claim/finish. Chave privilegiada fica no servidor.
Testes locais: node --test cloud/tests.mjs. Sem dependências npm. Runtime Node é ferramenta de desenvolvimento, não requisito do MiniPC worker.
A integração Postgres/Auth real ainda requer ambiente autenticado, isolamento, quotas, export/restauração e aprovação de publicação. Não usar HTTP local na internet. Ver docs/CLOUD_BRIDGE.md e docs/CLOUD_READINESS.md.
