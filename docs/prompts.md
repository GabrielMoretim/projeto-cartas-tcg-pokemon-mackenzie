# Histórico de prompts

Registro de como usei o assistente de IA (Claude) neste projeto. O trabalho aconteceu numa conversa contínua, e não em blocos CREATE separados por etapa. Os trechos entre aspas são partes literais das minhas mensagens; os resultados estão resumidos. Cada resultado só entrou no repositório depois de eu executar os comandos, rodar os testes ou abrir o dashboard e conferir.

## Regras de trabalho que defini

- Pedi “o passo a passo detalhado para a gnt ir andando junto”, avançando só quando eu confirmasse que o passo anterior tinha dado certo.
- Pedi “sempre me retorne codigos apartados para eu realmente ir seguindo o passo a passo”.
- Eu colava de volta as saídas dos comandos e os prints do dashboard, e a IA corrigia a partir deles.

## 1. Especificação, plano e tarefas

**Prompt:** o enunciado do projeto, os links da página de direcionamentos e do console do RustFS, e “me ajude a fazer esse projeto completo”.
**Resultado:** repositório inicial com coletor, silver (Pydantic), gold (DuckDB), as cinco perguntas, as carteiras, o dashboard, testes, ADRs e os artefatos de `specs/` (persona e objetivos, especificação, plano e tarefas).
**O que validei:** instalei as dependências e rodei a suíte na minha máquina (28 testes passaram).
**Limite do processo:** os artefatos de `specs/` foram criados junto com o código inicial, no mesmo commit; não houve uma etapa de especificação revisada antes da implementação.

## 2. Plano guiado de execução

**Prompt:** os pedidos das regras de trabalho acima.
**Resultado:** um roteiro por etapas (ambiente, Git, repositório, coleta, agendamento, dados, desafio e entrega), liberado um passo por vez.
**O que validei:** executei cada passo e só pedi o seguinte depois de confirmar a saída.

## 3. Implementação

### 3.1 Escolha da coleção
**Contexto:** a primeira sugestão (POR) tinha a booster box acima de R$ 1.000 com a PTAX do dia, então a carteira `selado` não compraria nenhuma unidade.
**Prompt:** colei a saída do script que compara os preços das coleções livres e escrevi “confio em vc para fazer essas escolhas (as melhores para o projeto)”.
**Resultado:** a IA comparou as coleções pelo preço da booster box em reais e recomendou a PBL (ME05: Pitch Black).
**O que validei:** conferi no lake que a PBL estava livre e rodei um ensaio local em que a carteira `selado` comprou 1 unidade.

### 3.2 Boletim da PTAX
**Contexto:** a silver saiu com 0 cotações de câmbio e a carteira falhou por falta de PTAX no primeiro dia.
**Prompt:** colei o erro do `daily` e o conteúdo dos arquivos de PTAX do bruto.
**Resultado:** a IA percebeu que a API devolve `Fechamento PTAX`, e não `Fechamento`, e corrigiu o filtro (ADR 0010).
**O que validei:** rodei os testes e reconstruí a silver a partir do bruto, que ficou intacto; a silver passou a ter as cotações.

### 3.3 Agendamento no GitHub Actions
**Contexto:** uma execução repetida pelo botão de reexecutar usou o commit antigo e regravou a silver sem cotações.
**Prompt:** colei os logs e os prints das execuções.
**Resultado:** a IA identificou o commit antigo; reconstruí a silver pelo meu computador e disparei uma execução nova.
**O que validei:** conferi no lake que a silver voltou a ter as cotações e que a execução nova mostrava o commit atual.

### 3.4 Selados na pergunta 2
**Prompt:** colei as raridades e a lista de selados da PBL.
**Resultado:** a pergunta 2 passou a usar só selados de varejo, sem *cases* nem displays (ADR 0009).
**O que validei:** a suíte continuou passando.

### 3.5 Dashboard com poucos dados
**Prompt:** colei os prints de todas as abas, que mostravam um erro de janela vazia e gráficos de um único ponto.
**Resultado:** cada aba passou a mostrar o próprio erro, e os gráficos e avisos foram ajustados para poucos dias de dados.
**O que validei:** abri o dashboard de novo e conferi aba por aba.

### 3.6 Falha de uma execução agendada e segundo horário de coleta
**Contexto:** uma execução do GitHub Actions falhou depois de 6 min 30 s (as normais levavam cerca de 50 s), e as execuções saíam bem depois do horário agendado.
**Prompt:** colei o print e perguntei se o erro vinha de já ter lido os dados do dia anterior.
**Resultado:** a IA explicou que a coleta é idempotente, levantou a hipótese de lentidão de uma fonte do Banco Central e propôs um segundo horário de coleta (ADR 0007).
**O que validei:** conferi no lake que os dias coletados estavam completos, sem lacunas. A causa exata da falha ficou como hipótese.

### 3.7 Testes das perguntas 2 a 5
**Prompt:** pedi para fechar a rastreabilidade com testes de unidade.
**Resultado:** testes sobre uma série sintética com resposta conhecida e rastreabilidade atualizada.
**O que validei:** rodei a suíte e os 35 testes passaram.

### 3.8 Novo visual do dashboard
**Prompt:** “achei a interface do dash meio sem vida e nao legal, tem como a gente recontruir a interface dele deixando mais tecnologico, bonita, e interessante?”
**Resultado:** tema próprio escuro, as três cartas mais valiosas no topo, faixa de indicadores, galeria de cartas e a composição das carteiras com imagens (`dashboard/visual.py` e `.streamlit/config.toml`).
**O que validei:** abri o dashboard e enviei prints de todas as abas; com eles, a IA corrigiu eixos cortados, o ranking por coleção e a base do dólar.

### 3.9 Janela de comparação da turma
**Prompt:** “é normal aparecer esses avisos nessas abas sendo q ja coletamos alguns bons dias?”
**Resultado:** a IA mostrou que uma coleção recém-chegada esvaziava a janela comum de todas e passou a exigir ao menos 3 dias de coleta por coleção, com teste.
**O que validei:** a suíte passou (36 testes) e as duas abas voltaram a desenhar os gráficos.

### 3.10 Aba Placar da turma
**Prompt:** “me ajude a criar uma aba de placar da turma no meu dashboard”.
**Resultado:** aba própria com a comparação na mesma janela ou desde o início de cada coleção, janela escolhida por coleções × dias, sigla vinda dos dados do lake e carteira com nome fora do contrato ignorada (ADR 0011).
**O que validei:** enviei os prints dos dois modos. No modo da mesma janela, a tela primeiro ficou vazia e, depois da primeira correção, a minha coleção aparecia fora da janela; a IA passou a dar prioridade à coleção do aluno. A suíte passou (41 testes).

### 3.11 Avisos da interface
**Prompt:** “quero tirar esses itens das minhas abas no dash” (os avisos de coleções sem histórico e a frase do intervalo de datas do placar).
**Resultado:** avisos removidos; a regra de mínimo de 3 dias continua valendo e o ADR 0011 foi ajustado.

### 3.12 README, capturas e sincronização com o Git
**Prompt:** pedi um README que explicasse o projeto e o dashboard para qualquer pessoa, depois a inclusão de capturas de tela e, por fim, o texto da série coletada.
**Resultado:** README com tabela do projeto, diagrama, guia do dashboard, limites do dado e capturas; scripts para corrigir textos colados com caracteres escapados.
**O que validei:** conferi o README no GitHub. Quando editei arquivos pelo navegador, o push local foi recusado, e resolvi com `git pull --rebase`, sem forçar.

## 4. Validação (ATAM)

**Prompt:** “tem como eu ja atualizar o atam.md?”
**Resultado:** o `docs/atam.md` ganhou os atributos de qualidade com os episódios reais do projeto, e a seção de resultados passou a ser gerada por `scripts/gerar_atam.py` a partir do gold local (resultado do desafio, sensibilidade à taxa de venda e frases calculadas).
**O que validei:** na coleta final, regerei a seção com os dados até 10/12/2026 (15 dias de série) e li a tabela e as frases antes do commit.

## 5. Encerramento da coleta

Depois da última coleta, em 10/12, desativei o workflow no GitHub, recarreguei os dados locais e conferi o README.

## 6. Decisões minhas, não da IA

- Aceitar a PBL como coleção definitiva.
- Aceitar a regra da carteira própria (ADR 0005) e commitá-la antes do primeiro cálculo oficial.
- Levar à mentoria o ponto da cesta de raras e registrar a decisão no ADR 0003.
- Manter a aba Limites do dado no dashboard, mesmo sem a página exigir.
- Usar a mesma janela como comparação padrão do placar.
- Retirar da tela os avisos de coleções com pouco histórico.
- Manter as anotações da mentoria no meu caderno, fora do repositório.
- Encerrar a coleta automática depois da última coleta, antes de o lake ser desligado.
