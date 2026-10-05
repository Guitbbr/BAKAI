# Teste real de restauração — 05/10/2026
Primeiro backup verificado: D:/Servidor/Backups/BAKAI/BAKAI_backup_2026-10-05_013018_693729.zip, 37.755 bytes, SHA256 41aa69aa54d5a9b1e9cfd3d336ce4c1d8da8d866fa3883663571b49164797b2e.
Restaurado em pasta temporária isolada: 36 arquivos validados contra manifest, SQLite integrity_check=ok, um job restaurado; CSV Inspector executado pelo Python usando o source restaurado, smoke test passou.
Backup posterior 013255_253722: SHA256 ccf1cc5f8188f4fdfb209f9a6fe8051de15f20bf72298eb168d51e916b706a90, dois jobs restaurados. Teste só em sandbox temporário, nenhum arquivo pessoal removido/produção sobrescrita.
Teste automatizado cobre rejeição de path traversal em ZIP, concorrência de claims, ausência de .env/inputs em backup e ausência de banco em offsite. Originais não modificados.
Fonte offsite local criada: BAKAI_backup_2026-10-05_013255_253722_source_only.zip, SHA256 1f060774ec76059c8cfd2135a096cd3334d1d9cd915b6bda5457fcaab57b8ffd. Arquivos posteriores incluem manifest de fonte e verificação CRC.
Limites: cloud upload não verificado; restauração de inputs/results não incluída; não houve restauração em outro computador ou desastre completo. Supervisor faz testes de restore em cada backup automático.

Backup automático testado pelo supervisor: BAKAI_backup_2026-10-05_014040_568703.zip, SHA256 26a200f2cfca36e969dd0a8ae565d506fc15599099b4109c75a01f3ac5121402; restore com 47 arquivos, três jobs, SQLite ok e smoke test aprovado. Cópia offsite source_only com SHA256 d38a92550ed9b41c9a276d262f3092961f9d024be51591d9285ddeca3d9948b0; chegada cloud não verificada.

## Work 2.1 — verificação final
Backup D:\Servidor\Backups\BAKAI\BAKAI_backup_2026-10-05_030543_764850.zip; SHA256 dbdf3b78787b7055fe4f0ccea6a621926db1082dd95ba494b7fc65f585a3a5b4. Restauração temporária: 80 arquivos, cinco jobs, SQLite ok, execução do código restaurado aprovada. Imports com PATH restrito ao Windows aprovados. Cópia source_only criada; UNVERIFIED OFFSITE SYNC. Evidência detalhada local em data/work2-1-final-backup.json.

Work3: backup043404_206734 restaurado com100 arquivos/cinco jobs, SHA2561179d35c8ff98a29c1997ef46c44068e0022ce42ca977057650a717b6fb1063e; smoke/SQLite ok. Snapshot final e cópia source_only em data/work3-final-backup.json.
