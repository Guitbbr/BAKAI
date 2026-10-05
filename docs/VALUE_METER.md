# Value Meter 2.1
Cada run pode receber manual_minutes, revisão, supervisão, valor/hora, custo execução e custo IA, marcados ESTIMATED ou MEASURED pelo responsável. Duração de execução é cronometrada pelo worker separadamente e marcada MEASURED.
Tempo poupado = manual − revisão − supervisão. Valor estimado = tempo poupado/60 × valor-hora. Líquido = valor − execução − IA. Duração de máquina NÃO é automaticamente tempo humano supervisionando. Se ganho for negativo, mostrar negativo; não clamping para fabricar ROI.
Dashboard mostra tempo, valor estimado, custo e líquido. Demo fica separado de resultados reais. Sem baseline não atribuir economia. Receita R$0 e clientes pagantes 0 refletem estado confirmado; piloto WorkingSP é candidato, não piloto ativo.
Exemplo fictício: 20 min manual, 3 min revisão, 1 min supervisão, R$50/h, R$0,10 execução, R$0 IA → 16 min, R$13,33 brutos, aproximadamente R$13,23 líquidos. Não é ganho comprovado de cliente.
Ganhos monetários são estimativas mesmo quando tempos foram medidos. Custos omitidos/energia/manutenção podem mudar resultado; custo de execução informado deve declarar o escopo do piloto. Não tratar estimativa como caixa recebido.
Endpoint /api/value agrega apenas runs SUCCEEDED com baseline, separando demo de não-demo. SQLiteMetricsRepository preserva métricas no banco/backup local; nada operacional vai ao OneDrive.
