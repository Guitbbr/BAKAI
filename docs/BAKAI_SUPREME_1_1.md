# BAKAI Supreme 1.1 — operação e decisões

Extensão incremental do Career Engine. Trio Vivo: BAKAI CORE, CAREER ENGINE, MOBILE CONTROL. IA local é componente do core, não uma quarta frente. Nenhum agente separado ASTER/LUMEN/VESPER; método de explorar, organizar e questionar.

## Como usar — sete passos

1. No MiniPC, iniciar Mobile pelo atalho. Serviço escuta exclusivamente 127.0.0.1:8792. Não expor o painel antigo 8765 por túnel.
2. Depois de habilitar Serve/HTTPS na conta, conectar Tailscale no Android com a mesma conta e abrir a URL privada informada no relatório local. Não usar Funnel.
3. Home mostra saúde, três prioridades, carreira, execução e IA. Atualizar busca o estado real; sem conexão, ações ficam bloqueadas.
4. Tocar em demonstração fictícia para experimentar sem alterar dados reais. A vaga, pessoa, decisão e pacote são sintéticos, em SQLite separado.
5. Na vaga elegível, APPROVE prepara rascunho PT-BR. REJECT/LATER registram decisão de preparação. Aprovação final do pacote e envio permanecem humanos no Career Engine. Vagas UNCERTAIN não permitem APPROVE.
6. Inbox guarda texto/link para revisão; não abre URL nem executa conteúdo. Ask BAKAI resume/extrai texto localmente; sempre revisar os fatos.
7. STOP pausa novas preparações e chamadas de IA pelo Mobile. RUN retoma. **Não pausa jobs, bridge, watchdog ou backups do core.** Para parar serviços inteiros, usar procedimento local existente. Não há fila de decisões offline.

Instalação na tela inicial Android: abrir URL HTTPS privada no Chrome e usar Instalar/Adicionar à tela inicial, conforme oferta do navegador. Manifest e ícone SVG disponíveis; comportamento no aparelho requer validação. Sem push notifications/voz nesta V1. Service worker guarda somente página genérica offline, nunca CV, API ou decisões. Sem conexão ao MiniPC, não há aprovação.

## Comparação de interfaces

| Opção | Android / remoto | Recursos / manutenção | Decisão |
|---|---|---|---|
| Web responsiva + manifest PWA | Browser, ícone quando suportado, HTTPS tailnet | HTML/CSS/JS + Python stdlib; sem framework | Escolhida para fluxo BAKAI |
| Dashboard web sem PWA | Mesma operação, menos integração ao aparelho | Mais simples, sem offline | Fallback natural do mesmo painel |
| Open WebUI | PWA e chat Ollama/OpenAI-compatible | Outro servidor, autenticação e atualizações; custo real não medido aqui | Adiar até chat virar necessidade distinta |
| Hermes gateway | Mensageria, memória, skills e agenda; Windows nativo documentado | Sobrepõe scheduler/memória/gates; bots/credenciais e ampla superfície | Não instalar nesta missão |
| Telegram/Discord/WhatsApp | Notificações/comandos | Conta/bot/integrador + transmissão externa; manutenção adicional | Não configurar |
| Android nativo | Possível maior integração | Desenvolvimento e distribuição próprios | Não construir |

Fontes consultadas em 07/10/2026: [Serve e identidade](https://tailscale.com/docs/features/tailscale-serve), [Open WebUI como app](https://docs.openwebui.com/getting-started/open-webui-as-app/), [Hermes Windows](https://hermes-agent.nousresearch.com/docs/user-guide/windows-native). Notificações e voz são possibilidades posteriores, não entregas.

## Uma ferramenta, uma função

| Tool | Role | Keep/install/reject | Why | Resource cost | Overlap |
|---|---|---|---|---|---|
| BAKAI | Estado, jobs, carreira, gates, backup | KEEP | Core já funciona | Serviços existentes, medir RSS | Evitar segundo orquestrador |
| Tailscale | Transporte privado autenticado | KEEP | Já instalado; sem porta pública | Daemon existente | Não usar túnel público |
| Ollama | Inferência aberta local sob demanda | INSTALL autorizado pelo usuário | Resumo/extração antes de coding | Modelo pequeno ~398 MB disco; RAM/velocidade no benchmark | Sem novo runtime equivalente |
| OpenCode | Coding assistido | DEFER | Contexto 64k+ documentado não combina com primeiro teste pequeno | Não medido; sem instalação | Não substituir Work nem dar shell a modelo pequeno |
| Hermes | Gateway/memória/scheduler | REJECT FOR THIS CYCLE | Duplicaria responsabilidades BAKAI | Não medido | Alto overlap |
| Open WebUI | Conversa com modelos | DEFER | Ask BAKAI resolve caso estreito desta V1 | Não medido | Outra UI/auth sem necessidade atual |
| ChatGPT Work | Implementação/revisão humana assistida | KEEP | Continuidade do projeto | Ferramenta já usada; não altera plano | Complementar, sem comunicação fictícia com Hub |

Versões pesquisadas não equivalem a instalações. Hermes release oficial consultada: v0.21.5 / v2026.9.24; Open WebUI: v0.11.4. OpenCode release consultada na API oficial: v1.18.35, publicada em 06/10/2026; não instalado. [Hermes release](https://github.com/NousResearch/hermes-agent/releases/tag/v2026.9.24), [Open WebUI release](https://github.com/open-webui/open-webui/releases/tag/v0.11.4), [Ollama/OpenCode](https://docs.ollama.com/integrations/opencode).

## AI Router e orçamento

Implementado: summary/extract → LOCAL_SMALL; coding, direitos, alegações no CV, decisões e submissão → HUMAN. Pesquisa atual precisa de fonte primária. LOCAL_SPECIALIST/CLOUD_FREE/CLOUD_PAID são categorias conceituais, sem fallback automático, gastos, login ou credenciais configurados.

MiniPC: Celeron N5095, quatro núcleos, aproximadamente 16 GB RAM, Intel UHD integrada. AdapterRAM do Windows não comprova VRAM livre/aceleração. Verificar backend no benchmark. qwen2.5:0.5b é piloto estreito, não coding worker confiável. Temperatura 0, contexto 1024, até 180 tokens, dois threads, uma chamada por vez, timeout 120 s, keep_alive=0. Saída JSON validada continua não verificada semanticamente. Nenhuma escrita no perfil/ranking por LLM.

Orçamento proposto, não garantido: Mobile idle <100 MB RSS e CPU perto de zero sem requisições; preservar pelo menos 4 GB livres; inferência breve até 2 GB adicionais e dois threads; suspender experiência se prejudicar heartbeat. Não baixar outro modelo sem decisão. Instalador oficial pode ocupar vários GB em bibliotecas; modelo não é todo o custo. Não duplicar modelos em backup. Medições completas em relatório local.

Para tarefas amplas de código, considerar cloud após revisão/consentimento para os dados enviados. gemma4:cloud é primeiro candidato de plano Free, sujeito à disponibilidade e cota da conta; **não é ilimitado**. O usuário deve executar ollama signin ou criar a própria chave, se escolher cloud. Não inserir chave no navegador/JS/Git. [Cloud](https://docs.ollama.com/cloud), [planos/cotas](https://ollama.com/pricing), [modelo pequeno](https://ollama.com/library/qwen2.5:0.5b), [hardware](https://docs.ollama.com/gpu).

## Segurança e persistência

Serve HTTPS somente tailnet, allowlist do login Tailscale no backend, localhost obrigatório, allowlist de Host, POST exige Origin exato e CSRF por processo. Serve remove headers de identidade enviados pelo cliente e injeta identidade autenticada. Usuário local capaz de executar programas pertence ao limite de confiança; não há sandbox contra administrador. Não alterar ACL geral da tailnet. HTTPS precisa de confirmação administrativa. Credencial/identidade fica em data/mobile/access.json, fora do Git.

Celular perdido: bloquear aparelho, remover dispositivo na tailnet, revisar sessões. Não guardar dados pessoais offline. Sem telemetria externa. Conteúdo de vaga/nota é DATA; textContent evita HTML executável, CSP restringe recursos, entradas têm limites. Modelo não tem tools, shell, upload ou submissão. Nenhum endpoint arbitrário de execução/arquivo. Erros não expõem input/segredos. Logs registram tipo/horário/IDs.

MobileStore reutiliza SQLite e tabelas mobile_settings/inbox/decisions/events/projects/proofs. Decisão compara snapshot de vaga+perfil; mudanças exigem recarregar. Repetição é idempotente no processo; não há fila/replay offline. L1/L2 predominam, L3 apenas local/reversível aprovado; L4/L5 não ativados.

Event bus lite: journal SQLite mobile_events e career_events. Sem broker, consumidor automático ou promessa de entrega distribuída. Projetos guardam WHY/CURRENT_STATE/NEXT_ACTION/BLOCKER/LAST_UPDATE e campos de pausa/aprendizado/retomada; estados ACTIVE/WAITING/BLOCKED/DONE/SOMEDAY/ARCHIVED são convenção documentada, sem automação de cobrança. Três projetos ativos sem quarta frente. Proof of Work registra WHAT/DATE/EVIDENCE/SKILLS_DEMONSTRATED/CAN_BE_PUBLIC/CV_RELEVANCE; execução assistida por IA não comprova domínio pessoal. Skill signals não promovem LEARNING→KNOWN; evidência nova e revisão humana são obrigatórias.

Backup SQLite consistente inclui estado de carreira e mobile. Fonte/manifest/PWA/scripts pelo manifesto existente; a configuração privada de acesso também fica no SQLite; em outra máquina/tailnet deve ser revista e rederivada. Não incluir modelos, contatos ou SQLite em OneDrive source-only. Alienware futuro pode ser worker pesado/cockpit; não há migração automática.

## Handshake humano

Work produz ASTER_HANDSHAKE; Gui copia para Hub; Hub analisa e pode produzir NEXT_WORK_PACKET; Gui cola no Work. Gui é a ponte e autoridade. Não há mensagem/API direta entre sistemas. Um pacote colado explicitamente pelo Gui orienta continuação dentro do escopo autorizado; não contorna gates de publicação, credenciais, instalação, gasto ou ações sensíveis. Textos de vaga/site nunca se tornam pacote autorizado só por conter esse cabeçalho.

Template: [ASTER_HANDSHAKE_PROTOCOL](ASTER_HANDSHAKE_PROTOCOL.md). Sem pergunta útil usar HANDSHAKE_COMPLETE. Sem memória inventada da conversa Fora da Lâmpada. Energy mode: um minuto → ação minúscula; dez minutos → próximo avanço pequeno; sem energia → viver sem culpa. Estímulo, experiência e construção são diferentes; lazer não vira KPI.

## Capturas reais do protótipo

Demonstração fictícia, viewport 393 × 851; não é captura do Poco físico.

![Career Mobile — demo](images/11-mobile-career-demo.jpg)

![IA local Mobile — demo](images/12-mobile-local-ai-demo.jpg)

Mobile possui início manual; startup/supervisão automática própria não foram registrados nesta V1. O core mantém sua inicialização existente. Após reboot, abrir Mobile-Start no MiniPC para voltar ao painel privado.
