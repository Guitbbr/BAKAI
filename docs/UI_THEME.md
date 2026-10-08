# BAKAI Citrus / Violet

Editar tokens e componentes em apps/mobile/style.css. Sincronizar com `node scripts/sync_theme.mjs` antes de testes/deploy cloud. cloud/src/theme.js e offline.html sao gerados; nao editar a paleta nesses arquivos diretamente.

| Uso | Token | Cor |
| --- | --- | --- |
| Fundo | --bg | #0B0914 |
| Superficie | --surface | #171223 |
| Card | --raised | #211930 |
| Acao principal | --brand | #7C3AED |
| ONLINE/sucesso | --lime / --success | #D4FF3F |
| Foco/energia | --citrus | #EFFF6B |
| Texto | --text | #F5F1FF |
| Texto secundario | --muted | #BEB2D0 |
| Pending/alerta | --warning | #FFE580 |
| Falha/offline | --danger | #FF9AA9 |

Roxo usa texto branco; lima usa texto escuro. Estados combinam legenda com cor. Navegacao ativa inclui aria-current no Mobile. Foco possui contorno citrico; campos respeitam fonte 16px e botoes toque >=44px. Projects passa de duas colunas para uma em 640px; nenhum dado pessoal e colocado no cache offline. A separacao Life/Studio e uma regra de dados/autorizacao, nao uma cor.

Checklist de manutencao: navegar Home/Inbox/Projects/Ask/Status/Money em desktop e celular; verificar estados reais e ficticios, texto longo, disabled e foco; conferir Money sem confundir economia e receita. Contraste medido esta em BAKAI_THEME_SYNC_REPORT.md; nao equivale a certificacao completa.
