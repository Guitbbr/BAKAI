# Auditoria read-only — 05/10/2026
| Item | Resultado observado |
|---|---|
| Computador | AZW MINI S, x64 |
| CPU | Intel Celeron N5095 2 GHz, 4 núcleos / 4 threads |
| RAM | 16.948.498.432 bytes, aproximadamente 15,79 GiB |
| GPU | Intel UHD Graphics; WMI informa 1 GiB, não representa toda a memória compartilhada |
| Windows | Windows 11 Home, build 10.0.26200, 64 bits |
| Virtualização | Firmware reporta desativada |
| Disco 0 | SSD SATA 256.060.514.304 bytes, GPT |
| C: | NTFS, 254,99 GB totais, 103,69 GB livres (96,57 GiB) |
| Disco 1 | JMicron Tech USB, 320.072.933.376 bytes, MBR |
| D: | MINIPC-DADOS, NTFS, 320,07 GB totais, 319,97 GB livres (297,99 GiB) |
| Volume recuperação | NTFS, aproximadamente 951 MB; sem letra |
| PowerShell | 7.6.5 |
| Git | 2.53.0.windows.3, runtime fornecido pelo Codex |
| Node | 24.19.0, runtime fornecido pelo Codex |
| Python | 3.12.14 no runtime Codex; comando python no PATH aponta para alias WindowsApps |
| Docker / npm / py | Não encontrados no PATH; não é prova de ausência em todo o disco |
| WSL | Executável presente; status informa subsistema não instalado |
| Energia | Alto desempenho; suspensão AC e DC configurada em zero |
| Acesso remoto | Serviço Tailscale em execução; autenticação/conectividade não verificadas |
| SSH agent | Parado; não equivale a servidor SSH |

Software relevante no registro: OneDrive 26.173.0906.0008, Rclone 1.75.1, KeePass 2.61.1, Proton VPN 5.1.8, Bitdefender VPN 27.3.5.11. Registro não cobre todos os aplicativos Store/portáteis.
Velocidade: SSD SATA interno e unidade USB externa identificados; throughput NÃO medido. Sem benchmark de escrita nesta fase. USB não confirma velocidade negociada nem saúde física do disco.
Conclusão: adequado para processamento de arquivos, regras, APIs e tarefas leves. Não instalar LLM local, Docker ou WSL para esta fundação. Runtime empacotado pode mudar com o aplicativo; worker futuro precisa de runtime próprio versionado.
Nenhuma configuração do sistema foi alterada. Startup, recuperação de crash, saúde de disco e restauração ainda não foram testados.
