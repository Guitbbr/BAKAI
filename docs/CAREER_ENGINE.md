# BAKAI Career Engine V1

Implementação local de preparação e acompanhamento. Não faz login, envia formulários, upload de CV, e-mail ou candidatura. Não abre porta, muda firewall ou depende do Alienware. Usa biblioteca padrão Python e o SQLite operacional existente, com tabelas career_*; dados profissionais não são enviados ao control plane cloud.

## GUI QUICK START

1. Área de Trabalho → BAKAI → 06 - Career Engine → Dashboard ou Menu.
2. Abra CV Master e compare PT_BR/EN_NL; no menu, opção 6 confirma sua revisão. Dados e datas do perfil são autorrelatados, não certificados pela BAKAI.
3. Escolha vaga e abra link oficial; confira cargo, requisitos, modalidade e disponibilidade. Adicione vaga por JSON na opção 2 quando necessário.
4. Opção 3 registra evidência e VERIFIED_OPEN; opção 4 classifica e escolhe APPLY_FIRST/APPLY_LATER/RESERVE/FUTURE/REJECTED. Sem verificação recente, fila principal é bloqueada.
5. Opção 5 prepara pacote PT_BR ou EN_NL em data/career/applications/ID. Revise CV, gaps, argumentos e checklist. Opção 7 exige aprovação explícita do pacote.
6. Envie manualmente no site. Só depois use opção 8 para marcar Applied, evidência e follow-up; nunca digite senhas no programa.
7. Registre Interview/Rejected/Offer/Withdrawn quando acontecer e use opção 1 para atualizar Dashboard. Programa não contata empresas nem envia follow-up.

## Fonte de verdade e versões

career_profiles no data/bakai.sqlite é a fonte de verdade. Cada alteração cria versão imutável v1/v2/... com changelog, data e fonte dos fatos. Dados bilíngues ficam pareados na mesma estrutura: experiências, formação, projetos, idiomas, skills, links e evidências. MASTER_PT_BR e MASTER_EN_NL são derivados TXT/HTML da mesma versão; EN_NL significa inglês para mercado Holanda, não tradução holandesa pronta. Originais Word não são sobrescritos nem sincronizados por escrita.

KNOWN/LEARNING/PROJECT_EVIDENCE/NOT_PROVEN são evidências, não certificações. Projeto pessoal assistido por IA continua projeto pessoal. Gerador rejeita skill desconhecida e tentativa de alegar domínio de item LEARNING/NOT_PROVEN. Adaptação V1 permite selecionar skills verdadeiras; sugerir prioridades exige revisão. Edição de perfil é importação JSON validada pela opção 9, com changelog, que torna nova versão pendente de revisão. Não editar CV.txt para inventar skill: checksum rejeita pacote alterado na aprovação/registro.

Master contém campos de achievements/evidence_sources quando fornecidos; não calcula ou inventa conquistas quantitativas. CVs faltando fatos permanecem rascunho. A conclusão do programa nunca é prova de contratação.

## Radar e dados de vaga

Entrada JSON local assistida, sem scraping: company/title/country/location/work_mode/source/official_url/requirements/seniority/language/requirements_complete/notes. Origem pode ser careers oficial, LinkedIn, Gupy, Indeed, Vagas.com, Greenhouse, Lever, Workday ou outro ATS. Não há conector de busca agendada/API instalado nesta V1; a entrada pública assistida atende descoberta sem contornar proteção. Futuro feed oficial pode chamar add_job/verify, sem transmitir perfil.

Estados DISCOVERED, VERIFIED_OPEN, UNCERTAIN, CLOSED; tentativa duplicada retorna DUPLICATE com ID existente, sem criar outra candidatura. Remove parâmetros de tracking da URL e compara URL/empresa/cargo/país/localidade. Duas posições iguais na mesma cidade podem ser distintas: nesta V1 o dedupe conservador exige revisão manual de eventual colisão antes de admitir outra vaga.

VERIFIED_OPEN exige evidência da mesma URL e declaração de quem conferiu página pública ou feed oficial. Busca/indexação isolada não verifica abertura. Redirect para lista geral/inacessível gera UNCERTAIN; não presume CLOSED. Validade máxima de sete dias; reabrir site antes de aplicar, e reconfirmar disponibilidade. Gate não substitui observação humana de prazo ou botão de candidatura.

## Análise, ranking e gates

Classificação transparente: APLICAR_AGORA, BOA_APOSTA, STRETCH_CONTROLADA, FUTURO, DESCARTAR. Mostra matches KNOWN, gaps LEARNING/NOT_PROVEN e razões de idioma, local, modalidade, senioridade, direção e revisão da experiência/formação. Descrição incompleta impede APLICAR_AGORA. Senior/Lead/Head/Manager não entram APPLY_FIRST/APPLY_LATER. Presencial exige decisão excepcional. Mobilidade e direito de trabalho não são inferidos; cidadania declarada fica com sua fonte, sem conselho jurídico.

Ranking ordena apenas vagas abertas recentes por categoria, número de gaps e descoberta. Não é porcentagem de contratação, e correspondência de palavra-chave não comprova experiência. Sinônimos/nível avançado em requisitos exigem revisão: matching é literal conservador. Preferências brasileiras/híbrido/remoto e funções de busca ficam no perfil; disponibilidade internacional não é presumida.

Pacote guarda versão/hash do perfil, vaga e CV; aprovação exige perfil revisado, vaga aberta e pacote intacto. Mudança no perfil/vaga/verificação invalida aprovação; aprovação de mais de 24h deve ser refeita antes de registrar Applied. CLOSED sai da fila e bloqueia envio registrado. Applied é registro manual de ação já feita, nunca uma ação externa. Candidatura já registrada não pode ser duplicada.

## Dashboard e daily brief

HTML local em data/career/dashboard.html, sem servidor novo e sem JavaScript externo. Mostra CV MASTER STATUS, NEW JOBS, VERIFIED OPEN, APPLY FIRST, APPLICATIONS e FOLLOW UPS. Não é ao vivo: menu opção 1 regenera. Links oficiais abrem no navegador; nenhum dado de currículo é anexado ao link.

data/career/daily_brief.json é interface para futuro Radar Único: contagens, follow-ups e sinais de skill nas vagas verificadas. Ainda não há rotina diária agendada nem envio ao Radar. Outcomes são registros; rejeições não demonstram que um skill causou resultado. Follow-up é lembrete local, sem envio automático. Datas de eventos são ISO UTC; follow-up AAAA-MM-DD.

## Backup e reversibilidade

Reutiliza bakai.backup: backup SQLite consistente inclui perfis, vagas, pacotes, tracking, changelog e career_assets. Cópias binárias dos DOCX catalogados ficam em career_assets com SHA-256 e podem ser recuperadas sem sobrescrever destino (restore_import exige arquivo novo). Currículos HTML/TXT e dashboard são regeneráveis da fonte SQLite; rascunhos externos em legacy_import ainda não incorporados ao banco precisam de proteção separada. Extratos são auxiliares, não fonte de verdade.

Backup local D: é privado. Offsite automático existente permanece source/docs-only, excluindo SQLite e data/career; não transmite currículo. Cloud backup Supabase não inclui Career Engine, que permanece local. Teste isolado de recuperação confere perfil/pacote/asset sem tocar produção. Não apagar banco inteiro para desinstalar: parar de usar o menu e preservar backup; tabelas career_* adicionadas não mudam jobs existentes. Remoção definitiva de dados requer decisão humana e política de retenção, não implementada.

ACL da pasta data foi restringida ao usuário operacional e SYSTEM, protegendo SQLite/WAL/SHM/arquivos derivados; administradores ainda podem tomar posse. Backup deve ter proteção equivalente; não é criptografia contra perda física. Não imprimir contatos em logs. Arquivos pessoais continuam fora do Git.

## Legacy import do Alienware

Área privada: data/career/legacy_import/. Copiar arquivos recuperados para novos nomes, preservar originais, catalogar hash/tamanho/data/idioma e comparar com versão corrente. Registrar assets via register_import; só salvar perfil depois da comparação e revisão, com nova versão/changelog. Importar arquivo não o torna fonte principal. Fonte atual é escolhida por instrução do usuário, não apenas mtime. Nenhuma conexão ao Alienware ou dependência dele.

## Testes e demonstração

Python independente em C:/BAKAI/runtime/python-3.13.16/python.exe:

```text
python.exe -m unittest discover -s tests -p test_career.py -v
python.exe -m bakai.career_demo
python.exe -m bakai.career menu
```

Executar na pasta do projeto usando o caminho completo do runtime. Demo usa data/career/demo/fixture.sqlite, pessoa/empresa fictícias, aprovação simulada rotulada e zero rede. Não gera candidatura real nem invade o tracking principal. Fixtures reproduzíveis ficam no código; dados profissionais atuais ficam privados.
