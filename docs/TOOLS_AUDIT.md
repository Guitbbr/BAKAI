# Ferramentas — Work 2.0, 05/10/2026
Auditoria: PATH, pastas Program Files, registro e winget source winget. Consulta sem source tentou msstore e foi cancelada por contratos não aceitos; nenhuma aceitação realizada. Nenhuma atualização de apps pessoais.
| Ferramenta | Classe | Ação/razão |
|---|---|---|
| Git 2.53, Python 3.12.14, Node 24.19, PowerShell 7.6.5 | INSTALLED | runtimes Codex adequados; sem duplicatas |
| Everything 1.4.1.1032 x64 | INSTALL → INSTALLED | portable oficial, SHA256 verificado; busca sob demanda, sem serviço/autostart/plugin HTTP |
| GitHub CLI 2.102.0 | INSTALL → INSTALLED | portable oficial GitHub, checksums da release verificados; nenhum login/publicação |
| 7-Zip | UNNECESSARY nesta rodada | biblioteca zipfile faz backup; utilitário extra não necessário |
| Sysinternals | OPTIONAL | diagnóstico básico via scripts Windows já disponível; instalar se investigação exigir |
| VS Code | OPTIONAL | editor extra não necessário ao MVP; evitar Electron em background |
| Tailscale 1.102.4 | INSTALLED | preexistente; sem configuração ou expansão de acesso |
| TeamViewer 15.82.6 | INSTALLED | preexistente; não alterado; avaliar consolidar remoto futuramente |
| RustDesk / OpenSSH Server / túneis | OPTIONAL com aprovação | não instalados/configurados |
| Docker/WSL/VM/Ollama/Kubernetes/Postgres local/Elasticsearch | REJECTED agora | sem necessidade comprovada, consumo/complexidade |
Everything: C:/BAKAI/tools/Everything/Everything.exe. GitHub CLI: C:/BAKAI/tools/GitHubCLI/bin/gh.exe. Não adicionados ao PATH global.
Everything portable está disponível, mas índice global/serviço NTFS não foi ativado. Search-Files.ps1 abre busca manual; Computer-Assist Search já busca metadados no workspace BAKAI sem índice externo. Não alegar busca instantânea global até configurar e testar índice.
Fontes: https://www.voidtools.com/downloads/ e https://github.com/cli/cli/releases/tag/v2.102.0; URLs/versões confirmadas por winget e sites oficiais.
