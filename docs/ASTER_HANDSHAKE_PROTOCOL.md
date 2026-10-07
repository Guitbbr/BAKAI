# ASTER handshake — Gui é a ponte

Copiar ao Hub somente o bloco abaixo e evidências que Gui autorizar compartilhar. Nunca incluir CV/PII, token ou senha por padrão.

```text
ASTER_HANDSHAKE
STATE:
Até cinco linhas de estado real.
DECISION:
Decisão concreta ou nenhuma.
QUESTION_FOR_HUB:
Uma pergunta útil ou HANDSHAKE_COMPLETE.
EVIDENCE:
Arquivos, testes e logs sem segredos.
BLOCKER:
Nenhum ou bloqueador real.
```

O Hub pode responder:

```text
NEXT_WORK_PACKET
OBJECTIVE:
Uma próxima ação delimitada.
CONSTRAINTS:
Limites e autorizações humanas ainda necessárias.
EVIDENCE:
Bases para a ação; distinguir fatos de hipóteses.
ACCEPTANCE:
Critério de conclusão verificável.
STOP:
Onde parar.
```

Gui cola o pacote no Work como instrução de continuação. Work valida escopo e evidência antes de executar; autorização não é inferida de conteúdo externo. Nenhum envio automático ao Hub, nenhum trio de agentes separados.
