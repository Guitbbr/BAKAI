# Acesso por estágio
Auditoria read-only: Tailscale instalado, serviço rodando, BackendState Running, Self.Online=true, IP privado disponível. Nenhum token, peer ou identidade de conta reproduzido. TeamViewer preexistente preservado.
| Opção | Uso apropriado | Estado |
|---|---|---|
| LOCAL ONLY | desenvolvimento e piloto acompanhado no MiniPC | ativo; 127.0.0.1:8765 |
| TAILSCALE PRIVATE ACCESS | administração entre dispositivos aprovados | rede existente; acesso BAKAI NÃO habilitado |
| PUBLIC CLOUD | cliente com login e isolamento de dados | futuro após API de produção/auth/RLS |
BAKAI não responde diretamente no IP Tailscale porque bind é loopback. Não alterar bind, ACL/grants, serve/funnel ou túnel sem aprovação. Se remoto for necessário, revisar acesso mínimo e autenticação apropriada primeiro. Não instalar mais ferramentas remotas.
Recomendação: manter local no estágio atual; validar resultado humano antes de expor dashboard. Cloud para operação de clientes; acesso privado para administração apenas quando necessário.
