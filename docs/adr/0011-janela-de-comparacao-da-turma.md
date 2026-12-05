# ADR 0011: Janela de comparação da turma

**Status:** aceito

**Contexto:** as coleções da turma começaram a ser coletadas em dias diferentes, e alguns colegas pararam de atualizar ou chegaram depois. A primeira regra, "do último dia de início ao primeiro dia de fim", falhou duas vezes com dados reais: em 02/12 a aba Coleções ficou vazia porque uma coleção nova começou naquele dia, e em 03/12 o placar da turma ficou vazio porque uma coleção parada e uma recém-chegada fizeram o início passar do fim. Além disso, a coleção 23237 (MEW) não está na tabela do projeto, porque a página permite coleções de 2023 quando faltam coleções, e uma colega gravou uma carteira com nome fora do contrato (`PPP`).

**Decisão:**
1. Só entram nas comparações da turma coleções com pelo menos 3 dias de dados (`MIN_DIAS_COMPARACAO`).
2. A janela comum é a que maximiza coleções incluídas multiplicadas pelos dias, com no mínimo 3 dias, dando prioridade às janelas que incluem a coleção do próprio aluno. Coleções que ficam fora da janela (começaram depois ou pararam antes) são listadas no placar. O aviso sobre coleções com menos de 3 dias foi retirado das telas para não poluí-las, mas a regra continua valendo.
3. O placar oferece também o modo "desde o início de cada coleção", com o aviso de que os períodos diferem.
4. Nomes de carteira fora do contrato (`selado`, `cesta_raras`, `propria`, `dolar`, `cdi`) são ignorados e listados.
5. A sigla de cada coleção vem dos dados do lake (`dim_colecao`), e não da tabela fixa do projeto.

**Consequências:** o placar nunca fica vazio por causa de uma única coleção, mas a janela escolhida muda quando um colega para ou chega, então os números do placar podem variar de um dia para o outro por esse motivo, além do preço. Quem fica fora da janela não aparece no ranking daquele dia. A página do projeto sustenta comparar coleções na mesma janela; a alternativa de comparar desde o início de cada uma foi mantida só como opção.

**Ponto de sensibilidade (ATAM):** o critério (coleções vezes dias) privilegia incluir muitas coleções em janelas longas. A prioridade para a coleção do aluno foi acrescentada depois do teste com dados reais de 03/12, em que a PBL ficou fora da janela escolhida porque três coleções que começaram em 17/11 somavam mais área; outro critério produziria outro placar.
