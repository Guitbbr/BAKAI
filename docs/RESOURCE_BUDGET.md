# Orçamento operacional medido — 2.1
Meta background: RAM permanente <250 MB; CPU atribuída à BAKAI idle <5%; disco/logs limitados.
Medição independente em Windows PowerShell do sistema, Python próprio; Codex permaneceu aberto sem tarefas pesadas deste agente durante a janela.
BASELINE sistema, BAKAI parada: CPU 12,1%. Sistema com BAKAI: CPU 26,3%. Diferença global +14,2 pontos, com desktop/background não controlados, portanto sem causalidade.
BAKAI ONLY: soma de CPU acumulada dos três PIDs antes/depois de 15,26 segundos / duração / quatro processadores lógicos = 0,409% da CPU total. RAM working sets somados: 77,92 MiB. Ambos abaixo das metas; working set não mede memória privada exata e pode contar páginas compartilhadas.
Método e raw result: scripts/Measure-ResourceBudget.ps1 e data/resource-budget.json. Não chamar diferença do sistema de CPU BAKAI. Amostra curta não valida dias de estabilidade.
Disco: input máximo 2 MB, 50 mil linhas, orçamento de inputs 200 MB; recusa quando livre <2 GB. Não apaga automaticamente. Findings em até mil detalhes, contagem total preservada. Logs 500 KB + três versões por logger. Backups retenção SAFE MODE sem exclusão; monitorar crescimento e revisar retenção de sete diários antes de implementar expurgo.

Work 3.0: 77,81 MiB, CPU atribuível 0,486%, janela 15,26 s; sistema parado31% / ligado20,4%, diferença global não causal. Bridge/controller são opcionais e não ficaram em background; esta amostra mede os três processos locais.
