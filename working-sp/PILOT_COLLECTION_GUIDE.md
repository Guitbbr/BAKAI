# Primeiro piloto WorkingSP — roteiro para Guilherme
Objetivo: uma rotina, uma cópia CSV autorizada, um tempo antes/depois e revisão do responsável. Não é necessário implantar cloud para começar.

## PASSO 1 — converse com o operador por 20 minutos
Use as dez perguntas do PILOT_INTERVIEW.md no dashboard Pilot. Comece: “Qual conferência de arquivo você repete e gostaria de terminar mais rápido?”. Escolha uma rotina com regra verificável e responsável disponível. Se não houver dor recorrente, escolha outra rotina antes de desenvolver.

## PASSO 2 — peça uma amostra e autorização
Peça uma exportação CSV de um ciclo e a lista das conferências feitas manualmente. O responsável prepara a cópia e registra: “Autorizo a BAKAI a analisar esta cópia anonimizada para validar [rotina], somente localmente, sem alterar o original ou enviar dados a terceiros”. Registre função do autorizador, data, finalidade e prazo de retenção; não precisa incluir dados pessoais no arquivo. Se não houver autorização, não analisar.

## PASSO 3 — anonimize uma cópia
Preserve o original no local habitual; não o coloque no Git, OneDrive de fonte ou chat. Na cópia, remova nomes, CPF, e-mails, telefones, dados bancários, cartões e outros identificadores pessoais. Remova CNPJ quando não for necessário à regra. Substitua chaves necessárias por códigos fictícios consistentes como P001/P002, mantendo igualdade entre ocorrências e arquivos. A tabela que liga códigos a pessoas fica com o responsável, fora da BAKAI.
Preserve headers, tipos, separador, relações, duplicatas e casos inválidos que serão avaliados. Generalize datas/valores sensíveis se isso não destruir a regra. Remova texto livre identificável. Alterar valores pode limitar conclusões financeiras; registre exatamente o que foi transformado. Pseudônimos não garantem anonimização: o responsável deve revisar possibilidade de reidentificação antes de liberar.
Se a exportação for XLSX, peça ao operador exportação CSV da aba relevante usando sua ferramenta habitual; não renomeie a extensão. Limite2MB, até50mil linhas. Revise a cópia visualmente antes de enviar.

## PASSO 4 — registre o tempo ANTES
Cronometre somente trabalho ativo do ciclo manual completo; registre início/fim, interrupções e resultado. Se apenas estimado pelo operador, marque ESTIMATED; só marque MEASURED quando houver cronometragem. Guarde a referência humana dos erros conhecidos antes de ver o relatório BAKAI.

## PASSO 5 — execute e revise
Abra Pilot, salve descoberta real, confirme autorização/anonimização, envie a cópia e configure colunas/regras. Informe tempo manual, revisão esperada, supervisão, custo-hora e custos. O sistema mede duração BAKAI e registra hash/tamanho/data. Após a execução, cronometre revisão e supervisão reais e registre evidência no PILOT_EVIDENCE_WORKSHEET.md.
Cada achado: verdadeiro positivo ou falso positivo. Compare também com referência humana para registrar problema não detectado; achados não equivalem a cobranças duplicadas. Registre útil/não útil, usaria novamente e motivo. Ajuste premissas com responsável antes de concluir ROI.

## PASSO 6 — repita e converse sobre pagamento
Até três ciclos reais diferentes. Com apenas um, resultado PRELIMINARY. Para preservar comparações no software atual, crie uma descoberta separada por ciclo com nome “[rotina] — ciclo1/2/3”; não reanalise por cima da única evidência. Consolidar na worksheet privada. Case privado só depois de validação humana, com limites e aprovação para eventual divulgação.
Pergunte: “Se essa conferência funcionasse todo mês nesse processo, faria sentido pagar para manter? Qual faixa e qual condição tornariam isso viável?”. Registre resposta literal e data; ausência de resposta não significa intenção de compra.

## O que entregar à BAKAI
Rotina; caminho da cópia CSV anonimizada; autorização; headers/regras; tempo manual e ESTIMATED/MEASURED. Não enviar credenciais. Evidências preenchidas ficam em data/pilots/ fora do Git/OneDrive; este guia é somente modelo sem dados de cliente.
