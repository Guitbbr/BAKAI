# DECISIONS
- Supreme 2.0 muda a numeração: L0 leitura; L1 seguro; L2 auditado; L3 humano; L4 proibido por padrão. Não interpretar números da 1.1 sem versão.
- Um SQLite e um Mobile; nenhum servidor de IA adicional.
- Separação lógica por domínio, não isolamento criptográfico nem autorização multiusuário. O administrador privado autorizado vê ambas as áreas. Nunca expor a clientes sem política de acesso e filtro no servidor.
- SAFE_MODE e PAUSE controlam a nova camada e preparações/IA Mobile; core saudável continua. Não prometer suspensão de jobs existentes.
- Inbox approve = ACKNOWLEDGED; não concede poderes a shell, publicação ou pagamento.
- Cloud futura não tem credenciais, fallback ou envio automático de notas.
- URLs de arquivos no registry são referências textuais; não oferecem leitura arbitrária.

Supreme 2.1: executar intents fixos no Worker existente; não confundir DONE técnico com verdade de IA. Startup exige prova desassistida; preservar AtLogon se S4U falhar. Desktop aponta para senha local, sem senha em OneDrive/Git. Segundo e-mail e MFA não são automaticamente herdados do Proton.
