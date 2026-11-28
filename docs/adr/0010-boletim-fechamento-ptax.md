\# ADR 0010: Nome do boletim de fechamento da PTAX



\*\*Status:\*\* aceito



\*\*Contexto:\*\* a especificação do projeto diz que o boletim de fechamento tem `tipoBoletim` igual a `Fechamento`. A resposta real da API do Banco Central, observada em `raw/bcb\_ptax/group\_id=24688/data=2026-11-25/cotacao.json`, traz o valor `Fechamento PTAX`. Com o filtro por igualdade exata, a primeira execução da silver gravou 0 cotações de câmbio e a carteira falhou por falta de PTAX no primeiro dia.



\*\*Decisão:\*\* a silver aceita qualquer boletim cujo nome comece com `Fechamento`. O valor gravado na coluna `boletim` continua sendo `Fechamento`, como o contrato comum da turma exige, e o modelo Pydantic continua rejeitando qualquer outro valor.



\*\*Consequências:\*\*

\- O bruto não foi afetado e a silver foi reconstruída com um único comando (`python -m tcg rebuild`), o que confirma a reconstrução prevista na especificação.

\- Uma execução agendada com o código antigo regravou a silver vazia; a reconstrução local e uma nova execução com o código atual a corrigiram.

\- Vale avisar o professor e os colegas: quem filtrar por igualdade exata terá a silver de câmbio vazia.

