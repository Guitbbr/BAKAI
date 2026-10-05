# Cloud readiness — Work 3
Prontos localmente: interfaces, control plane DEV SQLite separado, comunicação outbound e testes HTTP, schema/migration/seed DEV, API Cloudflare candidata, login admin e dashboard responsivo de leitura. Chaves falsas somente nos testes; env.example sem segredos. Gitignore cobre .env, .dev.vars, SQLite, data, uploads e resultados.
Pendente: login GitHub; aprovação para criar/upload de repo PRIVADO; intervenção Cloudflare/Supabase; aplicação SQL em projeto novo; testes reais de Auth/RLS/RPC, quota e logs; armazenamento protegido de arquivos; migração de piloto/estado e export/restauração em outra máquina. O adapter cloud usa PostgREST/RPC no backend candidato, ainda não validado com provider.
Escrita admin cloud e aprovação REVIEW/SENSITIVE não estão expostas. Candidate cloud executa SAFE; não há tipos de efeitos externos. Dashboard cloud consulta status/clients/runs/automations/metrics; piloto ainda local e indicado como pendente de migração. Uma UI preparada não equivale a acesso remoto disponível.
Nenhum serviço criado, custo contratado ou deploy. Script deploy_cloud.ps1 falha fechado; Preflight é somente leitura. CI atualizada com testes Python/Node, não executada no GitHub.
Fontes oficiais consultadas: https://supabase.com/docs/guides/database/postgres/row-level-security e https://developers.cloudflare.com/workers/platform/limits/ .

Work4: migration002 e consulta admin de pilotos (somente resumo) preparadas/testadas com mocks; nenhuma sincronização de dados reais ou SQL aplicada. Plano mínimo e aprovações em CLOUD_MINIMUM_RELEASE_PLAN.md.
