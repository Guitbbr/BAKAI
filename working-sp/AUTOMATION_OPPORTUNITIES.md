# Top 3 — hipóteses para validar
Todas as estimativas são qualitativas, sem dados operacionais. Frequência, tempo humano e impacto financeiro reais estão desconhecidos.
| Prioridade / oportunidade | Frequência hipótese | Tempo humano | Dor hipótese | Impacto financeiro | Viabilidade | Risco | Desenvolvimento estimado | Reuso | Valor mensal |
|---|---|---|---|---|---|---|---|---|---|
| 1. Validar e normalizar exportações CSV/Excel | semanal/mensal a confirmar | medir | campos inválidos/retrabalho | indireto, não medido | alta se formatos estáveis | baixo em sandbox anonimizado | 1–3 dias após amostras | alto | desconhecido |
| 2. Pré-conciliação e relatório de divergências | diário/semanal a confirmar | medir | comparação manual | não assumir recuperação de receita | média; depende de IDs e regras | médio, revisão humana obrigatória | 3–7 dias após regras | alto | desconhecido |
| 3. Resumo administrativo de pendências | semanal a confirmar | medir | consolidação de status | indireto | alta se dados disponíveis | baixo sem envio automático | 1–3 dias após dados | alto | desconhecido |
Estimativas são esforço inicial, não prazo contratado. Prioridade usa segurança, dependência e reutilização; não score financeiro inventado.
FIRST BAKAI PILOT: validador de exportações administrativas/financeiras. Entrada cópia anonimizada CSV; saída relatório de colunas ausentes, formatos, linhas duplicadas e valores inválidos. Preservar fonte, reportar exceções e exigir revisão; sem afirmar duplicidade de cobrança apenas por igualdade de linha.
Se processo não usa exportações ou não representa dor relevante, abandonar hipótese e escolher outra rotina com responsável.
Aceitação futura: referência humana rotulada, todos os casos de validação conhecidos detectados, nenhuma alteração de entrada, relatório reproduzível; medir tempo antes/depois em ao menos três execuções. Não construir integração antes disso.
Valor mensal = (minutos antes − minutos depois − revisão adicional) × frequência mensal / 60 × custo-hora validado. Custo = cloud + IA + energia incremental + suporte + amortização da implantação. ROI = valor/custo; se custo zero reportar valor e não divisão por zero.
