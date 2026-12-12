# Cartas Pokémon como ativo de coleção

![coleta-diaria](https://github.com/GabrielMoretim/projeto-cartas-tcg-pokemon-mackenzie/actions/workflows/coleta_diaria.yml/badge.svg)

Pipeline de dados diário que trata cartas e produtos selados de Pokémon TCG como **ativos de coleção**: coleta os preços em dólar, converte pela PTAX do dia, guarda tudo num data lake e responde cinco perguntas de investimento em reais. O projeto fecha com um desafio: **R$ 1.000 em cartas e selados contra deixar o dinheiro em dólar ou no CDI**.

| | |
|---|---|
| **Aluno** | Gabriel Moretim |
| **Disciplina** | Data Collection and Storage, MBA em Engenharia de Dados (Mackenzie) |
| **Coleção escolhida** | ME05: Pitch Black (PBL), groupId 24688, lançada em 17/07/2026 |
| **Série de preços** | coleta diária de 26/11/2026 a 10/12/2026 (15 dias) |
| **Lacunas na série** | nenhuma até o momento |
| **Repositório** | https://github.com/GabrielMoretim/projeto-cartas-tcg-pokemon-mackenzie |

## Demonstrativo do dashboard

![Visão geral do dashboard](docs/img/visao-geral.png)

| Comparação entre coleções da turma | Desafio da carteira de R$ 1.000 |
|---|---|
| ![Comparação entre coleções](docs/img/colecoes.png) | ![Desafio da carteira](docs/img/carteira.png) |

*O dashboard lê o data lake em tempo real, então os números mudam a cada dia de coleta. Para abrir o seu, veja "Como ver o dashboard" mais abaixo.*

## O que o projeto responde

1. Quais cartas mais valorizaram e desvalorizaram em reais, e quanto do movimento veio do câmbio?
2. O selado guardou valor melhor que as cartas avulsas de raridade alta?
3. Qual coleção da turma valorizou mais no período?
4. Onde o valor de cada coleção está concentrado (por raridade e por carta)?
5. Quais cartas deram mais retorno para o risco?

**Desafio da carteira de R$ 1.000.** Cada carteira compra no primeiro dia de coleta, em unidades inteiras, e é avaliada todo dia pelo valor de liquidação (taxa de venda do marketplace de 15%, e também sem taxa, com a PTAX de compra):

| Carteira | Regra |
|---|---|
| Booster box | 1 booster box da coleção; a sobra fica em caixa |
| Cesta de raras | R$ 100 em cada uma das 10 cartas de maior preço |
| Carteira própria | 50% em Elite Trainer Box e 50% em 5 cartas de raridade alta (ADR 0005) |
| Dólar parado | R$ 1.000 convertidos pela PTAX de venda do dia 1 |
| CDI | R$ 1.000 corrigidos pelo CDI de cada dia útil |

## Como funciona

```mermaid
flowchart LR
    A["TCGplayer (via TCGCSV)"] --> C["collect.py"]
    B["Banco Central: PTAX e CDI"] --> C
    C --> R[("raw/ imutável")]
    R --> S["silver.py: Pydantic + Parquet"]
    S --> Q["quarentena/"]
    S --> G["gold.py: modelo dimensional no DuckDB"]
    G --> D["Dashboard Streamlit"]
    G --> K["carteira.py"]
    K --> T[("gold_turma/carteira/")]
```

| Camada | Código | Onde grava |
|---|---|---|
| Coleta | `src/tcg/collect.py` | `raw/tcgplayer`, `raw/bcb_ptax`, `raw/bcb_cdi` |
| Silver | `src/tcg/models.py`, `src/tcg/silver.py` | `silver/*`, `quarentena/` |
| Gold | `src/tcg/gold.py` | `gold/group_id=X/` e `data/gold.duckdb` |
| Perguntas | `src/tcg/analytics.py` | (consulta o gold) |
| Carteira | `src/tcg/carteira.py` | `gold_turma/carteira/group_id=X/carteira.parquet` |
| Dashboard | `dashboard/app.py`, `dashboard/visual.py` | (consulta o gold) |

Estrutura do data lake (bucket `tcg`, RustFS da turma):

```
tcg/
├── raw/<fonte>/group_id=<id>/data=<AAAA-MM-DD>/        bruto, nunca sobrescrito
├── silver/<tabela>/group_id=<id>/...                   Parquet tipado e validado
├── gold/group_id=<id>/                                 modelo dimensional
├── gold_turma/carteira/group_id=<id>/carteira.parquet  resultado do desafio
└── quarentena/                                         registros rejeitados
```

Escolhas de projeto que mais pesam no resultado:

- **Bruto imutável e coleta idempotente:** rodar duas vezes no mesmo dia não duplica nem regrava nada.
- **Data de referência:** o TCGCSV atualiza por volta de 20h UTC; antes disso a coleta grava o dia anterior, para nunca guardar preço velho como se fosse de hoje (ADR 0007).
- **Câmbio:** cada preço usa a última PTAX de fechamento conhecida, nunca uma posterior. Fim de semana e feriado usam a cotação do dia útil anterior (ADR 0002).
- **Preço ausente é nulo, não zero.** Só na avaliação da carteira o último preço observado é carregado, e esses dias são contados e exibidos (ADR 0006).
- **Reconstrução com um comando:** silver, gold e carteira saem do bruto com `python -m tcg rebuild`.

## Como ver o dashboard

O dashboard lê os dados do data lake da turma, então precisa das credenciais dele (a senha está na página do projeto da disciplina). Pré-requisitos: Python 3.11 ou superior e Git.

**Windows (Prompt de Comando):**

```
git clone https://github.com/GabrielMoretim/projeto-cartas-tcg-pokemon-mackenzie.git
cd projeto-cartas-tcg-pokemon-mackenzie
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

**Linux ou macOS:**

```bash
git clone https://github.com/GabrielMoretim/projeto-cartas-tcg-pokemon-mackenzie.git
cd projeto-cartas-tcg-pokemon-mackenzie
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Abra o arquivo `.env` e preencha só `S3_SECRET_KEY` com a senha da turma (o restante já está configurado para a coleção PBL). Depois:

```
set PYTHONPATH=src
streamlit run dashboard\app.py
```

(no Linux ou macOS: `export PYTHONPATH=src` e `streamlit run dashboard/app.py`).

O navegador abre em `http://localhost:8501`. Na **primeira abertura**, clique em **"Atualizar dados do lake"** na barra lateral: ele monta o gold local a partir do lake, só lendo. As abas mostram as cinco perguntas, o desafio da carteira e o placar da turma; o seletor da barra lateral alterna reais e dólar e a taxa de venda (15% ou sem taxa).

## Rodar o pipeline (autor)

| Comando | O que faz |
|---|---|
| `python -m tcg check-colecao` | lista as coleções já ocupadas no lake (usar antes da 1ª gravação) |
| `python -m tcg collect` | coleta o dia (TCGplayer, PTAX e CDI) para o `raw/` |
| `python -m tcg rebuild` | reconstrói silver, gold e carteira só a partir do bruto |
| `python -m tcg daily` | coleta e reconstrói (é o que o agendamento executa) |
| `python -m pytest -q` | roda a suíte de testes |

Com `STORE=local` no `.env`, tudo é gravado em `data/lake/`, sem tocar no lake da turma. Os atalhos `make daily`, `make rebuild` e `make test` fazem o mesmo em Linux e macOS.

## Agendamento

O workflow `.github/workflows/coleta_diaria.yml` executa `python -m tcg daily` duas vezes por dia (21h30 e 23h30 UTC). O GitHub costuma atrasar execuções agendadas em algumas horas; isso não perde dado, porque a coleta decide a data pelo horário em que roda e a segunda execução do dia só confirma o que já existe. Credenciais ficam em *Settings → Secrets and variables → Actions*: secrets `S3_ENDPOINT`, `S3_ACCESS_KEY`, `S3_SECRET_KEY` e variables `GROUP_ID`, `RESPONSAVEL`.

## Testes

A suíte cobre: idempotência e imutabilidade da coleta; contrato e quarentena da silver; a regra de câmbio na semana de 09 a 13/10/2026 (fim de semana e feriado); as cinco perguntas com resposta conhecida; e a carteira (unidades inteiras, nenhuma informação do futuro, CDI só em dia útil, preço carregado).

## Decisões e documentação

| Documento | Conteúdo |
|---|---|
| [`docs/adr/`](docs/adr/) | 11 decisões de arquitetura: modelo estrela, câmbio, carteiras, taxa de venda, carteira própria, preço carregado, bruto imutável, CDI, selados na pergunta 2, boletim da PTAX, janela de comparação da turma |
| [`docs/atam.md`](docs/atam.md) | análise de atributos de qualidade e sensibilidade |
| [`docs/rastreabilidade.md`](docs/rastreabilidade.md) | pergunta → tabela → função → teste → painel |
| [`specs/`](specs/) | persona, objetivos, especificação, plano e tarefas |
| [`docs/prompts.md`](docs/prompts.md) | histórico dos prompts usados com o assistente de IA |

## Por que esta coleção

A PBL foi escolhida depois de comparar os preços reais do TCGCSV em 27/11/2026. A booster box custava US$ 167,73 (cerca de R$ 964 pela PTAX de venda do dia 1), então cabe nos R$ 1.000 do desafio e a carteira `selado` compra 1 unidade. Em PRE, WHT, SFA e 30C não há booster box com preço; em JTG, PFL, POR, SCR e DRI a caixa custa mais de R$ 1.000. A PBL também tem 11 cartas acima de US$ 5 (pergunta 5) e Elite Trainer Box (carteira própria). O script `scripts/inspecionar.py` repete essa comparação.

## Limites do dado

- O `market_price` do TCGplayer vem de vendas recentes nos EUA, em dólar, sem separar a condição da carta; não inclui frete, taxas nem o preço praticado no Brasil.
- A PTAX é taxa de referência: cartão internacional paga outra cotação, com spread e IOF. O CDI entra sem imposto de renda.
- A série tem poucas semanas: ela descreve o que aconteceu, não prevê nem recomenda compra.
- Cada carteira conta a partir do primeiro dia de coleta da própria coleção; coleções que começaram em dias diferentes não são diretamente comparáveis. No placar da turma, a comparação padrão mede todas as coleções na mesma janela (ADR 0011); a pergunta 3 também usa janela comum.
- Na regra literal da cesta de raras (R$ 100 por carta, unidades inteiras), as cartas mais caras não são compradas e o valor fica em caixa; ver o ADR 0003.

## Estrutura do repositório

```
.
├── .github/workflows/coleta_diaria.yml   agendamento da coleta
├── .streamlit/config.toml                tema do dashboard
├── dashboard/                            app.py (telas) e visual.py (identidade visual)
├── docs/                                 ADRs, ATAM, rastreabilidade, prompts
├── scripts/inspecionar.py                comparação de coleções antes da escolha
├── specs/                                artefatos de especificação
├── src/tcg/                              coleta, silver, gold, perguntas e carteira
├── tests/                                testes de unidade e integração
├── Makefile, pytest.ini, requirements.txt, .env.example
└── README.md
```
