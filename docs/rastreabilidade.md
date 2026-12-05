# Rastreabilidade

| # | Pergunta | Tabelas gold | Função | Teste | Painel |
|---|---|---|---|---|---|
| 1 | Cartas que mais valorizaram/desvalorizaram (carta × câmbio × cruzado) | `fato_preco_diario`, `dim_produto` | `analytics.pergunta1` | `test_analytics.py` (decomposição 10%/5%/15,5%, filtro de US$ 1, nulo não vira zero) | Aba Valorização |
| 2 | Selado × cartas Double Rare+ (base 100) | `fato_preco_diario`, `dim_produto` | `pergunta2` | `test_perguntas.py::test_pergunta2_...` (base 100, exclusão de cases; ADR 0009) | Aba Selado × cartas |
| 3 | Coleção da turma que mais valorizou (+ PTAX) | `fato_preco_diario`, `dim_colecao`, `fato_cambio_diario` | `pergunta3` | `test_perguntas.py::test_pergunta3_...` e `test_colecao_recem_chegada_...` (janela comum, Code Card fora, coleção nova não esvazia a comparação) | Aba Coleções |
| 4 | Concentração por raridade e cartas que somam 80% | `fato_preco_diario`, `dim_produto` | `pergunta4` | `test_perguntas.py::test_pergunta4_...` (soma 100%, 7 cartas para 80%) | Aba Concentração |
| 5 | Retorno × volatilidade (> US$ 5) | `fato_preco_diario`, `dim_produto` | `pergunta5` | `test_perguntas.py::test_pergunta5_...` (filtro em dólar, mínimo de 3 dias) | Aba Risco × retorno |
| Desafio | 5 carteiras contra dólar e CDI | `fato_preco_diario`, `fato_cambio_diario` | `carteira.calcular` | `test_carteira.py` (unidades inteiras, sem informação do futuro, CDI só em dia útil, preço carregado) | Aba Carteira de R$ 1.000 |
| Câmbio | Última cotação conhecida (09/10 a 13/10/2026) | `fato_cambio_diario` | `gold.construir` | `test_pipeline.py::test_ptax_fim_de_semana_e_feriado_usam_a_sexta` | todas |
| Coleta | Idempotência e bruto imutável | `raw/` | `collect.coletar` | `test_collect.py` | (sem painel) |
| Placar | Turma com taxas de dólar/CDI diferentes e coleções que começaram em dias diferentes | `gold_turma/carteira` | `analytics.placar_janela` | `test_analytics.py::test_placar_janela_...` (janela comum, coleção parada ou recém-chegada, prioridade da coleção do aluno, carteira fora do contrato) | Aba Placar da turma |
