# \# Histórico de prompts

# 

# Registro dos prompts usados com o assistente de IA (Claude) na construção do projeto, na ordem em que ocorreram. Trechos entre aspas são resumos; o texto integral da conversa está disponível se solicitado.

# 

# \## 1. Especificação e primeira implementação (25/11/2026)

# \*\*Contexto:\*\* enunciado do projeto do módulo e link da página do projeto.

# \*\*Prompt:\*\* pedi ajuda para fazer o projeto completo (pipeline Pokémon TCG, lakehouse DuckDB/Parquet, modelo dimensional, dashboard em Streamlit e desafio da carteira).

# \*\*Resultado:\*\* repositório inicial com coletor, silver (Pydantic), gold (DuckDB), cinco perguntas, carteiras, dashboard, testes e ADRs.

# \*\*O que validei:\*\* rodei a suíte de testes na minha máquina (28 passaram) e conferi a estrutura no GitHub.

# 

# \## 2. Passo a passo guiado

# \*\*Prompt:\*\* pedi um roteiro detalhado, um passo por vez, com blocos de código separados, avançando só quando cada passo desse certo.

# \*\*Resultado:\*\* preparação de ambiente, Git, repositório no GitHub, .env, escolha da coleção, coleta, agendamento e dashboard.

# 

# \## 3. Escolha da coleção com dados reais

# \*\*Contexto:\*\* a booster box da POR custava mais de R$ 1.000 com a PTAX do dia.

# \*\*Prompt:\*\* colei a saída do script de inspeção (preços reais do TCGCSV) e pedi ajuda para escolher.

# \*\*Resultado:\*\* troquei para a PBL (ME05: Pitch Black), cuja booster box cabe nos R$ 1.000.

# \*\*Ajuste meu:\*\* conferi a lista de coleções livres no lake antes da primeira gravação.

# 

# \## 4. Correção do boletim da PTAX

# \*\*Contexto:\*\* a silver saiu com 0 cotações de câmbio e a carteira falhou.

# \*\*Prompt:\*\* colei o erro e o JSON bruto da PTAX.

# \*\*Causa encontrada:\*\* o Banco Central devolve o boletim como "Fechamento PTAX", e o código procurava "Fechamento".

# \*\*Resultado:\*\* filtro corrigido para aceitar nomes que começam com "Fechamento"; reconstruí a silver a partir do bruto, que ficou intacto.

# 

# \## 5. Agendamento no GitHub Actions

# \*\*Contexto:\*\* a primeira execução repetiu um commit antigo e regravou a silver vazia.

# \*\*Resultado:\*\* reconstruí a silver pelo meu computador e confirmei com uma execução nova, com o código atual.

# 

# \## 6. Classificação de selados (ADR 0009)

# \*\*Prompt:\*\* colei as raridades e a lista de selados da PBL.

# \*\*Resultado:\*\* pergunta 2 passou a usar só selados de varejo, sem cases nem displays.

# 

# \## 7. Dashboard com poucos dados

# \*\*Contexto:\*\* erro "Neither start nor end can be NaT" na pergunta 5 e gráficos de 1 ponto.

# \*\*Prompt:\*\* colei os prints de todas as abas.

# \*\*Resultado:\*\* cada aba mostra seu próprio erro, avisos no lugar de gráficos vazios e placar da turma tolerante a diferenças na taxa de dólar/CDI.

# 

# \

## 8. Testes das perguntas 2 a 5
**Contexto:** a rastreabilidade ainda marcava "verificar com dados reais" nas perguntas 2 a 5.
**Prompt:** pedi para fechar a rastreabilidade com testes de unidade.
**Resultado:** testes sobre uma série sintética com resposta conhecida (índice base 100, janela comum, valor concentrado em 7 cartas, filtro de US$ 5) e rastreabilidade atualizada.
**O que validei:** rodei a suíte na minha máquina e os 35 testes passaram.

## 9. Novo visual do dashboard
**Contexto:** achei a interface padrão do Streamlit sem vida.
**Prompt:** pedi para reconstruir a interface de forma mais tecnológica, bonita e interessante.
**Resultado:** tema próprio escuro, "mão" com as três cartas mais valiosas da coleção no topo, faixa de indicadores, galeria de cartas na aba Valorização, gráficos com tema próprio e a composição das carteiras com as imagens das cartas (`dashboard/visual.py` e `.streamlit/config.toml`).
**O que validei:** abri o dashboard e enviei prints de todas as abas. Com eles, a IA corrigiu eixos cortados, o ranking por coleção e a base do dólar, e eu conferi a tela de novo antes do commit.

## 10. Janela de comparação da turma
**Contexto:** as abas Coleções e Risco × retorno apareciam vazias mesmo com uma semana de coleta.
**Prompt:** perguntei se era normal aparecerem os avisos de poucos dias.
**Resultado:** a IA identificou que uma coleção recém-chegada empurrava a janela comum para o dia atual e esvaziava a comparação de todas. Passou a valer o mínimo de 3 dias de coleta por coleção, com teste para o caso.
**O que validei:** a suíte passou (36 testes) e as duas abas voltaram a desenhar os gráficos.

## 11. Aba Placar da turma
**Contexto:** o placar da turma ficava escondido no fim da aba da carteira.
**Prompt:** pedi uma aba própria; depois colei os prints com o erro ao escolher a mesma janela para todas as coleções e, em seguida, apontei que a minha coleção tinha ficado fora da janela.
**Resultado:** aba nova com a comparação na mesma janela ou desde o início de cada coleção, janela escolhida por coleções × dias com prioridade para a coleção do aluno, sigla vinda dos dados do lake (a coleção 23237 aparece como MEW), carteira com nome fora do contrato (PPP, de um colega) ignorada e ADR 0011.
**O que validei:** testes unitários dos casos de coleção parada, recém-chegada e do aluno (42 testes passando) e prints dos dois modos de comparação.

## 12. Ajustes de interface
**Prompt:** pedi para retirar da tela os avisos de coleções sem histórico e a frase com o intervalo de datas do placar.
**Resultado:** avisos removidos das abas Coleções, Risco × retorno e Placar da turma. A regra de mínimo de 3 dias continua valendo, e o ADR 0011 foi ajustado para dizer isso.

## 13. README e documentação
**Contexto:** o README estava correto, mas eu queria que qualquer pessoa entendesse o projeto e conseguisse abrir o dashboard.
**Prompt:** pedi um README completo e, depois, a inclusão de capturas do dashboard.
**Resultado:** README com tabela do projeto, diagrama da arquitetura, guia para abrir o dashboard, comandos do pipeline, limites do dado e três capturas de tela, mais rastreabilidade atualizada.
**O que validei:** conferi o README no GitHub (selo verde, diagrama e imagens aparecendo). Textos colados do chat chegaram em alguns arquivos com barra invertida antes do sublinhado; localizei com uma busca e corrigi por script (rastreabilidade e ADRs 0005, 0009 e 0010).

## 14. Sincronização com o Git
**Contexto:** ao editar arquivos pelo navegador do GitHub, o push local passou a ser recusado.
**Prompt:** colei a mensagem de erro do push.
**Resultado:** a IA explicou que o GitHub tinha commits que eu não tinha localmente e orientou a usar `git pull --rebase`, sem `--force`, depois de conferir que os commits mexiam em arquivos diferentes.
**O que validei:** confirmei o histórico com `git log` e que o repositório local e o remoto ficaram iguais.

## Decisões minhas, não da IA

# \- Aceitar a PBL como coleção definitiva.

# \- Aceitar a regra da carteira própria (ADR 0005) e commitar o ADR antes do primeiro cálculo oficial.

# \- Levar à mentoria o ponto em aberto sobre a cesta de raras (ADR 0003).
- Manter a aba Limites do dado no dashboard, mesmo não sendo exigida pela página.
- Usar a mesma janela como comparação padrão do placar, já que a página sustenta comparar coleções na mesma janela.
- Retirar da tela os avisos de coleções com pouco histórico.
- Manter as anotações da mentoria no meu caderno, fora do repositório.
