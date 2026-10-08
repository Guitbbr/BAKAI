# Secure Hybrid Execution Fabric — contratos
## Boundary
LIFE: SQLite e arquivos local-first; um proprietário; Tailscale apenas. STUDIO: cloud web/Auth e demos existentes, sem acesso direto ao Home Worker. Não sincronizar request/result LIFE para cloud.
Novos registros locais relevantes levam domain, owner_id=BAKAI_OWNER, client_id=null, permissions OWNER_ONLY, data_location e retention LOCAL_KEEP_UNTIL_OWNER_REVIEW. Registry e inbox antigos ganharam metadados sem apagar conteúdo.
Isso não é tenant isolation de um portal cliente: não há endpoints de cliente e nenhuma permissão cross-tenant nova. RLS cloud atual continua ADMIN-only. Antes de clientes, exigir tenant_id/client_id, vínculo auth.uid()→tenant, owner, domínio STUDIO fixo, escopo de artefatos e retenção, com testes cliente A/B e LIFE. Service_role nunca vai para browser/worker local.

## Workers
HOME_WORKER BAKAI-WORKER-01: health, backup, arquivos restritos, data_check, small_ai, career existente, personal_automation, projects e classify. Apenas intents implementados podem criar jobs; anunciar capacidade ampla não habilita shell.
CLOUD_WORKER: API/control/coordenação atuais em Cloudflare, independente do MiniPC. Não existe consumidor cloud novo para jobs pessoais. Scheduler cloud nativo/execução genérica ainda não habilitados.
HEAVY_WORKER BAKAI-WORKER-HEAVY-01: arquitetura preparada para coding/large_ai/GPU/large_analysis/build/media, NOT ENROLLED. Não conectamos/instalamos no Alienware. Sem token compartilhado, sem fallback pago e sem modelo baixado.
Identidade Home outbound usa worker_id fixo e token dedicado já existente, revogável na cloud. Fabric local usa ACL do Windows e identidade OWNER_ONLY. Cada worker futuro exige credencial própria, revogação, last_seen, version e capabilities validados no servidor; capabilities declaradas não concedem autoridade.
Heavy offline retorna WAITING_FOR_HEAVY_WORKER no roteador preparado; CLOUD_FALLBACK_AVAILABLE apenas quando houver autorização explícita, sem execução automática. Nenhum heavy job executável exposto ao Mobile nesta V1.

## Execution Loop
Mobile HTTPS + identidade → parser limitado → módulo → matriz/modo → capability → SQLite durable → Worker → executor allowlisted → verificação → proof → DONE/FAILED.
STATUS/HEALTH_CHECK produzem relatório observado; DONE não significa que todos os serviços estão saudáveis. CREATE_NOTE/CREATE_TASK verificam conteúdo/domínio por read-back. UPDATE_PROJECT aceita apenas next_action e registra valor anterior para rollback. CLASSIFY sugere tipo por regras, sem prova de verdade. SUMMARIZE usa AIProvider local: schema/local transport verificados, conteúdo continua rascunho humano. DATA_CHECK_DEMO usa fixture sintética fixa.
RESEARCH/CAREER_RESEARCH: reconhecidos e aguardam WAITING_FOR_CAPABILITY. Não há busca web runtime validada; não inventar três vagas nem considerar as existentes verificadas. Nenhum shell, fonte Python, caminho livre ou URL executável em payload.
Jobs interrompidos ficam FAILED, sem retry automático que duplique side effects. Modo é reavaliado no claim e antes da execução. Fila offline permanece durável e Mobile mostra WAITING_FOR_WORKER. Não há transmissão automática de notas para cloud.
Proof: request, rota/capability, worker, início/fim, resultado, método de verificação, hashes, evidência local, erro e rollback quando aplicável. Hashes são integridade/auditoria local, não assinatura independente nem prova de fatos gerados por IA.

## Private Control vs Public Product
Private Control: minipc.tail8b01f6.ts.net:8443, Tailscale do proprietário.
Public Product: Cloudflare/Supabase atual com login admin; não é portal cliente pronto. BAKAI LIFE não publicado nele.
Marca preferida BAKAI; domínio potencial usebakai.com; social preferido @bakai. Disponibilidade não verificada; nenhuma compra/registro/publicação de marca feita.
OpenCode só após um experimento isolado com teste/diff/redteam/merge policy. Hermes segue não instalado.
