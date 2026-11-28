# \# ADR 0005 — Carteira `propria`

# 

# \*\*Status:\*\* aceito. Este commit é anterior ao primeiro cálculo oficial da carteira no data lake.

# 

# \*\*Regra (implementada em `montar\\\_propria`):\*\*

# \- 50% (R$ 500) em uma Elite Trainer Box: a mais barata com preço no 1º dia; se não houver, o selado mais barato com preço.

# \- 50% (R$ 500) repartidos igualmente (R$ 100 cada) entre as 5 cartas de raridade alta com preço mais próximo de US$ 10 no 1º dia.

# \- Unidades inteiras; a sobra fica em caixa e rende CDI.

# \- Só preços do 1º dia entram na escolha (sem informação do futuro).

# 

# \*\*Hipótese:\*\* cartas de raridade alta com preço de entrada baixo tendem a ter mais liquidez que as mais caras, e a ETB diversifica com um selado. É uma hipótese a testar, não uma recomendação.

# 

# \*\*Limitação:\*\* série curta (poucas semanas) e preço de venda dos EUA; o resultado descreve o período, não prevê.



\## Nota de transparência (ordem dos eventos)



1\. Antes deste ADR ser commitado, rodei o pipeline em modo local (`STORE=local`) como ensaio, primeiro com a coleção POR e depois com a PBL. Esses ensaios já usavam a regra rascunho desta carteira, e eu vi a composição que ela produziu para a PBL (1 Elite Trainer Box e 5 cartas).

2\. Depois disso, aceitei a regra sem alterá-la e commitei este ADR (commit 9560de7; a data e a hora constam no histórico do Git).

3\. O primeiro cálculo oficial da carteira, gravado em `gold\_turma/carteira/group\_id=24688/`, aconteceu depois desse commit.



A regra não foi ajustada com base em resultado de retorno. Registro a ordem acima para que quem avalia possa conferir o que é verificável: a data do commit no histórico do Git e o conteúdo do código de `montar\_propria`.

