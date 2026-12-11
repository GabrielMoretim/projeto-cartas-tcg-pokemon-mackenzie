# Validação ATAM

Análise dos compromissos de arquitetura do pipeline que trata cartas Pokémon como ativos de coleção: coleta diária, camadas bruta, silver e gold, dashboard e desafio da carteira. As evidências são os testes em `tests/`, as decisões em `docs/adr/` e episódios reais da coleta.

## 1. Atributos de qualidade

| Atributo | Cenário | Abordagem | Ponto de sensibilidade | Compromisso assumido | Risco que restou |
|---|---|---|---|---|---|
| Idempotência | A coleta roda mais de uma vez no mesmo dia (o agendamento tem dois horários) | O bruto só é gravado se a chave ainda não existe; respostas inválidas não são gravadas; teste de coleta repetida | Data de referência da coleta (ADR 0007) | Uma checagem de existência por objeto | Rodar antes das 20h30 UTC grava o dia anterior; tratado pela data de referência |
| Reprodutibilidade | A silver ou o gold saem errados | `python -m tcg rebuild` reconstrói silver, gold e carteira a partir do bruto imutável. Foi usado de verdade: depois da correção do boletim da PTAX (ADR 0010), a silver foi refeita sem tocar no bruto | Regras de limpeza da silver | Custo de reprocessar tudo | Um bruto gravado errado não se corrige; por isso ele é validado antes de ser gravado |
| Consistência entre alunos | Colegas gravam dados fora do contrato | Modelos Pydantic e schema Parquet fixos; quarentena para registros inválidos; gold com `union_by_name` e conversões tolerantes | Contrato comum da turma | Registros fora do contrato são rejeitados ou ignorados | Casos reais: uma carteira com nome fora do contrato (`PPP`) é ignorada e listada; uma coleção fora da tabela do projeto (23237, MEW) tem a sigla lida dos dados do lake (ADR 0011) |
| Aderência à especificação | A página do projeto e a resposta real da API divergem | Conferir a resposta real antes de filtrar; teste com o formato real | Nome do boletim de fechamento da PTAX | Aceitar variações do nome na silver, mantendo o valor do contrato na coluna | A API devolvia `Fechamento PTAX`, e não `Fechamento`; a silver saiu vazia até a correção (ADR 0010) |
| Correção financeira | Preço em dia sem PTAX (fim de semana, feriado) | `ASOF JOIN` com a última cotação conhecida, nunca posterior; teste na semana de 09 a 13/10/2026 | Regra de câmbio (ADR 0002) | Ignora cotação futura, mesmo que mais próxima | Primeiro dia de coleta sem PTAX anterior; mitigado pela coleta da PTAX dos últimos 7 dias |
| Sensibilidade a custo | A taxa de venda do marketplace muda | Carteiras avaliadas com taxa de 15% e sem taxa; resultado na seção 2 | Hipótese de taxa (ADR 0004) | Dobra as linhas do contrato de carteira | A conclusão pode depender da taxa; a seção 2 mede essa diferença |
| Observabilidade | Registros inválidos ou preço ausente | Quarentena por tabela, contagens no log da silver, dias com preço carregado nas carteiras (ADR 0006) | Regra do preço ausente | Armazenamento extra da quarentena | Carregar o último preço esconderia a falta de dado se não fosse exibido; o dashboard mostra esses dias |
| Disponibilidade da coleta | O agendador do GitHub atrasa ou uma execução falha | Dois horários por dia; PTAX e CDI recuperados nas execuções seguintes; o preço é gravado antes das fontes do Banco Central | Janela do TCGCSV: o preço do dia só existe uma vez | O preço de um dia perdido não se recupera | As execuções saíam cerca de 6 horas depois do horário e uma falhou após 6 min 30 s; a causa ficou registrada como hipótese (fonte externa lenta) e o dado do dia já estava salvo |
| Robustez da comparação entre alunos | Colegas começam em datas diferentes, param ou chegam tarde | Mínimo de 3 dias por coleção; janela comum que maximiza coleções × dias, com prioridade para a coleção do aluno; modo alternativo desde o início de cada coleção (ADR 0011) | Critério de escolha da janela | O placar pode mudar de um dia para o outro quando alguém para ou chega | A regra anterior (do último início ao primeiro fim) esvaziou duas abas com dados reais |
| Dependência externa | O lake da turma é desligado ao fim da disciplina | Capturas de tela no README registram o resultado; o pipeline roda em modo local (`STORE=local`) | Credenciais e disponibilidade do RustFS | O dashboard completo depende do lake | Depois do desligamento, o dashboard não abre lendo o lake; risco aceito |
| Aderência às regras de negócio | A regra da cesta de raras (R$ 100 por carta, unidade inteira) não compra as cartas mais caras | Leitura registrada no ADR 0003; a tela mostra as cartas não compradas | Valor reservado por carta | Parte da carteira fica em caixa rendendo CDI | Em várias coleções da turma a cesta ficou com retorno igual ao CDI (placar de 04/12) |

## 2. Resultado do desafio e sensibilidade à taxa de venda

Esta seção é gerada por `python scripts/gerar_atam.py` a partir do gold local da coleção PBL. Os números mudam a cada dia de coleta, e as frases são calculadas a partir deles.

<!-- resultados:inicio -->
Dados até 10/12/2026 (15 dias de série, desde 26/11/2026). Taxa de venda testada: 15%.

| Carteira | Retorno com taxa de 15% | Retorno sem taxa | Efeito da taxa | Perda máxima (com taxa) | Excesso sobre o CDI (com taxa) |
|---|---|---|---|---|---|
| Booster box | −10,19% | +5,01% | +15,20 p.p. | −4,59% | −10,65 p.p. |
| Cesta de raras | −3,61% | +0,94% | +4,55 p.p. | −0,98% | −4,07 p.p. |
| Carteira própria | −10,66% | +1,46% | +12,12 p.p. | −4,86% | −11,11 p.p. |
| Dólar parado | −0,19% | −0,19% | +0,00 p.p. | −3,51% | −0,65 p.p. |
| CDI | +0,46% | +0,46% | +0,00 p.p. | 0,00% | +0,00 p.p. |

- Com taxa de 15%, a carteira de maior retorno foi **CDI** (+0,46%); sem taxa, foi **Booster box** (+5,01%). A conclusão **muda** quando a taxa é retirada.
- Das 3 carteiras de ativos, superaram o CDI 0 com taxa e 3 sem taxa; superaram o dólar parado 0 com taxa e 3 sem taxa.
- Parte do capital que ficou em caixa no dia 1, rendendo CDI: Booster box 4%; Cesta de raras 70%; Carteira própria 21%.
- A cesta de raras não comprou 6 das 10 cartas de maior preço, porque a unidade inteira custa mais que os R$ 100 reservados para cada uma (ADR 0003).
<!-- resultados:fim -->

## 3. Limitações

- A série é curta (começa em 26/11/2026) e descreve o período, sem prever nem recomendar compra.
- O `market_price` do TCGplayer vem de vendas recentes nos EUA, em dólar, sem separar a condição da carta, e não inclui frete, taxas nem o preço praticado no Brasil.
- A PTAX é taxa de referência: o cartão internacional paga outra cotação, com spread e IOF. O CDI entra sem imposto de renda.
- A taxa de venda de 15% é uma hipótese e é cobrada uma única vez, na liquidação. Em uma série de poucas semanas ela domina o resultado (a seção 2 mostra o efeito em pontos percentuais), então a conclusão sobre as carteiras de ativos depende dela.
- As carteiras compram só no primeiro dia, em unidades inteiras, e não são rebalanceadas.
- Cada carteira conta a partir do primeiro dia de coleta da própria coleção; o placar da turma compara na mesma janela (ADR 0011).

## 4. Conclusão

O pipeline atende ao que foi pedido: coleta diária idempotente com bruto imutável, camadas reconstruíveis a partir do bruto, contrato comum validado, modelo dimensional com conversão pela PTAX do dia e dashboard com as cinco perguntas, o desafio da carteira e o placar da turma. Os episódios reais (nome do boletim da PTAX, janela de comparação da turma, atrasos do agendador) foram tratados e estão registrados em ADRs. Quanto ao investimento, a seção 2 deve ser lida como descrição do período: a diferença entre as colunas com e sem taxa mede o quanto o resultado depende da hipótese de taxa de venda, e a série curta não sustenta previsão.
