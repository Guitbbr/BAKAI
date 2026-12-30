# BAKAI — app Android (Obtainium)

App único do ecossistema BAKAI, versão **0.1.0**, publicado neste
repositório e distribuído por GitHub Release + Obtainium. Salas funcionais hoje:

- **BAKAI Control** — painel do MiniPC via rede privada Tailscale.
- **Idea Hub** — caderno de ideias e projetos **local-first**: funciona
  sem MiniPC, sem internet e sem nuvem (custo R$ 0). Dá para cadastrar
  ideia/projeto (título, descrição curta, tipo Ideia/Projeto, status
  Nova/Em andamento/Pausada/Concluída), listar, buscar por texto,
  filtrar por status, tocar num item para ver/editar e excluir com
  confirmação. Começa vazio, sem dados fictícios: o que aparece é só
  o que o dono cadastrou. Os dados ficam guardados no próprio celular
  (SharedPreferences + JSON). **Próximo passo:** sincronizar com o
  MiniPC, para o catálogo viver também no servidor central.
- **Aster Memory, MCP Studio e BAKAI Backup** — navegação pronta e
  telas honestas de "em construção", nada fingido. A Asteroid (sala da
  memória/agente) vem depois do Idea Hub, como o dono escolheu.

- **Linguagem:** Kotlin puro, zero dependências externas (build leve e robusto).
- **Segurança:** PIN local com hash + sal; MiniPC só pela rede privada
  Tailscale; nenhum segredo no código; `BAKAI_VAULT` intocável.
- **Distribuição:** GitHub Actions compila e publica o APK em Release;
  o Obtainium detecta e atualiza sozinho. Custo R$ 0.
- **Mascote:** Asteroid (`assets/asteroid-mascote.webp`).
- **Logo:** `assets/bakai-logo.webp` (B orbital com núcleo ciano e asteroide).

## Estrutura

```
app/                  código Android (MainActivity.kt, recursos, ícone)
server/               bakai-status.ps1 — serviço de status do MiniPC (só leitura)
docs/                 contrato app↔MiniPC e assinatura do APK
assets/               logo e mascote originais
(workflow na raiz do repo: .github/workflows/build-apk.yml)
```

## Publicar nova versão

1. Aumentar `versionCode`/`versionName` em `app/build.gradle.kts`.
2. Criar uma tag `vX.Y.Z` → o Actions (`.github/workflows/build-apk.yml`
   na raiz do repo) compila e publica `BAKAI.apk` numa Release.
3. No Obtainium: adicionar app pela URL https://github.com/Guitbbr/BAKAI
   — ele detecta as Releases novas e atualiza sozinho.
4. Assinatura definitiva: configurar os secrets (docs/ASSINATURA.md);
   sem eles, o workflow publica o APK debug como reserva.
