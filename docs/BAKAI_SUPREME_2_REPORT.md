# BAKAI SUPREME 2.0 — relatório incremental
Data: 2026-10-07. Continuação da Supreme 1.1; sem reconstrução do núcleo.

## PROJECT REGISTRY
REAL: dez módulos persistentes no SQLite existente. BAKAI Core ACTIVE; Career Engine ACTIVE; WorkingSP Pilot WAITING; Project Cash WAITING; Jornal do Gui/Radar WAITING; CristãoCoringa WAITING; Cursos WAITING; Liberty Eye PAUSED; GUI OS EXPERIMENTAL; Studio histórico ARCHIVED. Mobile é componente do Core e terceira frente de foco. Campos do prompt presentes; last_activity fica PENDING até haver atividade registrada, sem inventar datas históricas. A captura de inbox atualiza atividade do módulo. Locais desconhecidos estão PENDING LOCATION.

## BAKAI LIFE
Registro pessoal separado por domain=LIFE. Career, Radar, conteúdo, aprendizado, criação e GUI OS registrados. Nenhum CV foi publicado e nenhum módulo foi reconstruído.

## BAKAI STUDIO
domain=STUDIO para WorkingSP, Cash e histórico. Process Check → Pilot → Build → Care preservado. Separação lógica de dados/filtros/política, não RBAC multiusuário: o único administrador privado autorizado vê ambas as áreas. NÃO oferecer esta interface a clientes sem autorização por domínio no servidor e revisão específica.

## MOBILE COMMAND CENTER
REAL: Home, Inbox, Projects, Agents, Approvals, Ask BAKAI, Status e Money no Mobile existente. Filtro LIFE/STUDIO/SYSTEM, detalhes de projeto, módulo/tipo de inbox, consulta de estado e captura de TODO. URLs de arquivos são referências, não um explorador de arquivos. Autenticação privada Tailscale, origem/CSRF, localhost e ausência de cache privado preservadas.
HTTPS privado: https://minipc.tail8b01f6.ts.net:8443/ . Esse Mobile usa o MiniPC + Tailscale; não foi migrado para Pages/Workers. Cloud anterior continua separada. Cloud ONLINE não é afirmado sem verificação remota; a tela mostra PENDING. Poco e instalação PWA física PENDING USER. Sem novo autostart Mobile; reinício ainda exige o atalho existente.

## UNIVERSAL INBOX
REAL: TODO/REVIEW/APPROVAL/ERROR/OPPORTUNITY/IDEA, módulo, domínio, status e conteúdo local persistente. Notas antigas migradas idempotentemente, sem exclusão. Revisar/dispensar/adiar/registrar aprovação funcionam; approve somente em APPROVAL. ACKNOWLEDGED não executa publicação, candidatura ou pagamento. Últimos eventos organizacionais visíveis. Captura continua possível em SAFE_MODE para não perder ideias; execução nova é bloqueada.

## AUTONOMY MATRIX
Política versionada SUPREME_2_V1: L0 read-only; L1 safe auto; L2 auto+audit; L3 human gate; L4 forbidden. Numeração distinta da 1.1, sem reaproveitar significado antigo.
Health L1; backup/organização reversível/preparação L2; envio/publicação/WorkingSP real L3; pagamento/deleção/credenciais/segurança crítica L4 conservador. A matriz não instala executores: organização de arquivos e backup via Orchestrator ainda são protocolo para ferramentas existentes. RUN/PAUSE/SAFE_MODE persistentes. Modos bloqueiam nova preparação e IA no Mobile; permitem leitura/saúde/monitor/backup. Não desligam worker, não cancelam trabalho em andamento e não governam todos os produtores antigos de jobs.

## BAKAI AGENT
REAL: um coordenador determinístico sob demanda identifica módulo e domínio, aplica risco/mode/política e escolhe rota LOCAL_AI, DETERMINISTIC, HUMAN_GATE, FORBIDDEN ou EXISTING_TOOL_PROTOCOL. Tarefas seguras viram TODO auditado; leitura de estado e IA curta são executores presentes. Integração automática de novos jobs com Worker é protocolo futuro, não claim de execução já pronta. Nenhum swarm/LLM permanente/shell em linguagem natural.

## AI LOCAL
Ollama/qwen2.5:0.5b preservados, sob demanda, keep_alive=0, um pedido simultâneo. Benchmark anterior 26–31 s para fixtures curtas; não foi repetido sem necessidade. Modelo pequeno não autorizado para coding complexo, decisões críticas ou contexto longo.
REAL: AIProvider Protocol, OllamaLocal e CloudModel fail-closed, providers futuros OpenAI/OllamaCloud. Nenhuma autenticação/key/custo/envio/fallback cloud ativado. Classificação inicial de inbox é humana pelo tipo/módulo; não há classificador LLM novo validado.

## OPENCODE/HERMES DECISION
Não instalar. OpenCode pode preencher futura edição/teste com diff em workspace isolado; Hermes duplicaria coordenador/integradores antes de demonstrar demanda. Avaliação baseada em documentação oficial atual: [OpenCode permissions](https://opencode.ai/docs/permissions/), [Ollama integration](https://docs.ollama.com/integrations/opencode), [Hermes Windows](https://hermes-agent.nousresearch.com/docs/user-guide/windows-native). Protocolo em BAKAI_SELF_MAINTENANCE.md. Experimento coding não executado; pequeno modelo não demonstrou capacidade adequada.

## SELF-MAINTENANCE
Preparado apenas protocolo proposta → branch/workspace temporário → testes → diff review → política → merge humano/revisado → evidência/rollback. Nenhuma manutenção autônoma ampla nem alteração cega em produção.

## MONEY ENGINE
REAL: registro local de oportunidades (IDEA/LEAD/DISCOVERY/PILOT/PROPOSAL/WON/LOST), requisito de referência de evidência para estado além de IDEA, ledger de comprovantes somente leitura na UI, meta R$1.000. Uma referência cadastrada não equivale a verificação bancária/independente. Nenhuma oportunidade fictícia semeada. Nenhuma entrada de recebimento/pagamento pelo Mobile.

## REAL REVENUE
R$0,00 com evidência no registro; zero comprovantes e zero oportunidades registradas. Não é auditoria bancária da vida pessoal. Economia estimada nunca entra na receita. Clientes permanecem PENDING VERIFIED CUSTOMER EVIDENCE.

## WORKINGSP
PENDING REAL DATA. Sem inventar arquivo, rotina, tempo ou regras. Roteiro curto existente: working-sp/MENSAGEM_COLETA.md. Não bloqueia oportunidades Studio futuras.

## CRISTÃOCORINGA
CONTENT WAITING: ideias, pesquisa, rascunho, revisão, fila de publicação e calendário como próximos usos. Nenhum CMS/publicação automática.

## COURSES
LEARNING WAITING: curso, progresso, notas, tarefas e fila de aprendizado como escopo registrado; nenhum LMS construído.

## LIBERTY EYE
CREATIVE PAUSED: identificar localização/build/teste/ideias/próxima ação. Não migrado nem reconstruído.

## BRAIN ↔ ARM
REAL: docs/hub/HUB_STATE.md, HUB_TO_WORK.md, WORK_TO_HUB.md, DECISIONS.md, APPROVAL_INBOX.md e ASTER_HANDSHAKE.txt. Ponte manual copiar/colar feita pelo Guilherme. Nenhuma comunicação entre conversas fingida ou enviada automaticamente.

## BONUS COMMANDS
Treze comandos documentados em BAKAI_BONUS_COMMANDS.md. São protocolo humano/HUB; nenhum parser de shell/chat automático. Regra de sete dias documentada sem scheduler. Falhas devem ser classificadas TOOL/DATA/PERMISSION/MODEL/KNOWLEDGE/CODE/USER DECISION/EXTERNAL SERVICE antes de criar algo novo.

## WHAT WE REFUSED TO BUILD
Android nativo, CRM/LMS/CMS/game engine, swarm, Kubernetes, modelo grande, portal de cliente e finanças autônomas. Nenhum banco/servidor pesado novo, nenhuma ferramenta extra instalada, nenhum reboot ou mudança de acesso nesta missão.

## NEXT THREE OPTIONS
1. Usar a inbox para uma tarefa pessoal real e observar resultado útil.
2. Revisar uma vaga e o perfil Career para produzir candidatura correta, sem envio automático.
3. Fazer um Process Check com dados reais quando disponíveis; WorkingSP continua pendente.
Escolha recomendada /NEXT: uma tarefa real na inbox.

## ASTER_HANDSHAKE
STATE: camada organizacional incremental funcionando; limites documentados.
DECISION: LIFE/STUDIO + um Orchestrator; reutilizar SQLite/Mobile.
EVIDENCE: testes, screenshot, HTTPS e backup no bloco de verificação abaixo.
BLOCKER: Poco e dados WorkingSP PENDING USER/REAL DATA.
QUESTION_FOR_HUB: qual única tarefa real entra primeiro?

## Verification
97 testes Python PASS; 12 testes cloud Node PASS; sintaxe app.js PASS. HTTPS privado respondeu com registry=10, worker=ONLINE, mode=RUN, receita=0. Interface STUDIO observada; viewport 393 px, conteúdo 378 px, sem overflow. Screenshot docs/images/13-supreme2-projects-demo.jpg somente dados fictícios. Backup pré-mudança restaurado: 167 arquivos, SQLite ok, cinco jobs. Evidência de backup/recuperação final em data/mobile/SUPREME_2_VERIFICATION.json (privado local). O ZIP final deve preservar org_modules/org_inbox/org_settings/org_events/org_opportunities/org_receipts e todo histórico Career/core. Dados pessoais/CVs/configuração privada não pertencem a este relatório público de código.
