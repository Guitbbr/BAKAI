# BAKAI-WORKER-01 — plano, não serviço instalado
Suspensão já configurada em zero. Futuro runtime próprio fixado, conta com baixo privilégio, tarefa de inicialização após reboot e política de retry após crash. Testar reboot/crash apenas em janela autorizada.
Health check local e heartbeat HTTPS de saída, identificação autenticada, CPU/RAM/disco/last heartbeat/current job. Fila central durável e spool SQLite opcional para relatórios não enviados. Não registrar sucesso antes de persistir resultado.
Logs com redação, rotação por tamanho e retenção limitada; alertas por atraso e disco. Atualizações em janela e sem desabilitar permanentemente. Acesso Tailscale existente sujeito a revisão de ACL e autenticação; não abrir portas públicas.
Backup/restauração comprovados antes de 24/7. Monitorar energia/rede e medir custo incremental. Piloto manual primeiro.
