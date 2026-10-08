# Manutenção e avaliação de coding agents — 2026-10-07
## Decisão
Não instalar OpenCode ou Hermes nesta missão. OpenCode preenche futuramente edição/testes orientados por modelo em um workspace isolado; Hermes oferece um agente persistente e integrações mais amplas, que duplicariam funções ainda não validadas do BAKAI. Nenhum é necessário para registry, inbox e roteamento seguro.
OpenCode possui regras allow/ask/deny e padrões granulares, mas os padrões de permissão precisam ser revisados; não usar modo auto. [Documentação oficial](https://opencode.ai/docs/permissions/).
A integração oficial Ollama/OpenCode recomenda modelos/contexto adequados a coding; o pequeno qwen2.5:0.5b testado não demonstrou essa capacidade. [Integração oficial](https://docs.ollama.com/integrations/opencode).
Hermes documenta Windows nativo, com instalação e runtime próprios. Isso confirma uma possibilidade futura, não uma vantagem já medida neste MiniPC. [Windows oficial](https://hermes-agent.nousresearch.com/docs/user-guide/windows-native).

## Protocolo preparado; experimento não executado
1. Escolher uma correção pequena de documentação/teste com critério de sucesso.
2. Criar branch/workspace temporário sem dados privados nem credenciais.
3. Modelo propõe diff; comandos permitidos explicitamente, sem shell arbitrário.
4. Rodar testes apropriados, revisar diff e impacto em backup/segurança.
5. Aplicar matriz de autonomia versionada. Mudança crítica exige autorização específica.
6. Integrar somente após revisão; guardar commit/evidência/rollback. Nunca editar produção cegamente.
7. Restaurar commit anterior em workspace controlado se falhar; não apagar banco ou desfazer fatos humanos.

Nenhuma manutenção autônoma ampla, merge automático, agente permanente ou cloud autenticada habilitada.
