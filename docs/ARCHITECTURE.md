# BAKAI — arquitetura operacional

Celular/PC → HTTPS → Cloudflare (painel/API) ↔ Supabase (login/dados).
MiniPC inicia conexão HTTPS → busca job → worker executa → devolve resultado cloud.

GitHub privado guarda código. C:\BAKAI\bakai é o workspace operacional, com SQLite local em data/. Worker, bridge, watchdog e servidor local iniciam após login Windows. Nenhuma porta pública no MiniPC é necessária. O painel http://127.0.0.1:8765/ só funciona localmente no MiniPC; use a URL cloud no celular.

Cloudflare: https://bakai-control-plane.bakai-guitbbr.workers.dev/ . Supabase mantém jobs/runs/login. D:\Servidor\Backups\BAKAI guarda backup local, e subpasta cloud exporta dados da aplicação. C:\Users\gui_b\OneDrive\BAKAI_BACKUP contém cópia selecionada; confirmar sincronização remota.

MiniPC desligado: cloud e histórico continuam enquanto provedores estiverem saudáveis; worker OFFLINE, jobs locais e backup diário param. Cloud indisponível: serviços locais podem continuar; bridge aguarda conexão. Recuperação de Auth, segredos e arquivos originais é separada. Consulte CLOUD_RECOVERY.md e NEW_WORKER_RECOVERY.md.

Um ADMIN, um worker ativo, execução cloud DEMO-only. Portal cliente, envio de arquivo real e IA não são funcionalidades publicadas. Core congelado.
