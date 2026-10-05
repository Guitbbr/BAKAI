# WorkingSP — entrevista curta e um arquivo anonimizado
Ainda não há piloto real nem baseline confirmado. Coletar com quem executa a rotina, sem solicitar senhas.
1. Qual sistema/exportação gera o arquivo, qual formato e quais etapas você executa depois dele?
2. Com que frequência ocorre e quantos arquivos/linhas por ciclo?
3. Quem executa, quem revisa e quem autoriza o resultado?
4. Quanto tempo ativo leva um ciclo manual? Podemos cronometrar um exemplo?
5. Quais erros são mais frequentes e como você percebe que aconteceram?
6. Quanto retrabalho esses erros causam e em quais etapas?
7. Qual relatório/resultado você precisa receber para considerar a tarefa concluída?
8. Quais campos são obrigatórios, qual ID identifica um registro e quais regras/exceções devem ser respeitadas?
9. Qual o risco de um falso positivo ou problema não detectado, e quais dados precisamos anonimizar/remover?
10. Qual valor aproximado da hora de trabalho e quanto tempo de revisão/supervisão restaria com a BAKAI?

Receber: um CSV anonimizado autorizado + descrição curta da rotina + regras + tempos/valor-hora. Preservar original. Não executar pagamento, comunicação a cliente ou alteração de produção.
Arquivo privado deve ficar em data/pilots/ (fora do Git/OneDrive). Tipos e configuração podem ser registrados sem dados pessoais. XLSX exige adaptador futuro; não renomear XLSX como CSV.
Comparação: problemas encontrados manualmente, achados BAKAI, confirmados, falsos positivos, tempo manual, processamento, revisão e supervisão. Achados podem coexistir na mesma linha; não são necessariamente eventos de negócio distintos.
Gerador: `python -m bakai.pilot --sample <CSV> --evidence <JSON-local> --output data/pilots/PILOT_RESULT.md --authorized-anonymized`. Use runtime próprio definido em config/local.json. Exemplo de estrutura em examples/pilot-evidence.example.json, explicitamente fictício.
O documento canônico working-sp/PILOT_RESULT.md só deve ser produzido após revisão para garantir anonimização. O gerador recusa sobrescrever resultados anteriores. Não publicar case sem aprovação do cliente.
