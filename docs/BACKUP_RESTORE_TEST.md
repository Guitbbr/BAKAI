# Teste real de restauração — 05/10/2026
Primeiro backup verificado: D:/Servidor/Backups/BAKAI/BAKAI_backup_2026-10-05_013018_693729.zip, 37.755 bytes, SHA256 41aa69aa54d5a9b1e9cfd3d336ce4c1d8da8d866fa3883663571b49164797b2e.
Restaurado em pasta temporária isolada: 36 arquivos validados contra manifest, SQLite integrity_check=ok, um job restaurado; CSV Inspector executado pelo Python usando o source restaurado, smoke test passou.
Backup posterior 013255_253722: SHA256 ccf1cc5f8188f4fdfb209f9a6fe8051de15f20bf72298eb168d51e916b706a90, dois jobs restaurados. Teste só em sandbox temporário, nenhum arquivo pessoal removido/produção sobrescrita.
Teste automatizado cobre rejeição de path traversal em ZIP, concorrência de claims, ausência de .env/inputs em backup e ausência de banco em offsite. Originais não modificados.
Fonte offsite local criada: BAKAI_backup_2026-10-05_013255_253722_source_only.zip, SHA256 1f060774ec76059c8cfd2135a096cd3334d1d9cd915b6bda5457fcaab57b8ffd. Arquivos posteriores incluem manifest de fonte e verificação CRC.
Limites: cloud upload não verificado; restauração de inputs/results não incluída; não houve restauração em outro computador ou desastre completo. Supervisor faz testes de restore em cada backup automático.
