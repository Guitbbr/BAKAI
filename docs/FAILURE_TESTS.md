# Falhas — evidência Work 2.1
22 testes automatizados passaram no Python independente. Cobertura: CSV inválido/grande, espaço baixo simulado, lock SQLite com recuperação, tipo de job inválido, backup sem permissão preservando cópia anterior, valores inválidos, isolamento demo/real, autorização do piloto e formatos futuros.
Teste real scripts/Test-CrashRecovery.ps1: worker PID 16816 encerrado e recuperado como 9120; servidor PID 6324 encerrado e recuperado como 17860. Histórico preservado segundo o teste. Somente processos BAKAI com executável e argumentos conferidos foram encerrados.
Falha física de disco, dias de operação e reboot ainda não comprovados. Baixo espaço é simulação; não houve preenchimento do disco.
