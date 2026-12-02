"""Perguntas 2 a 5 sobre uma série sintética com resposta conhecida (1% ao dia, 6 dias)."""
import pandas as pd

from helpers import DIAS, fato_df
from tcg import analytics


def _df(*grupos):
    df = pd.concat(grupos, ignore_index=True)
    df["data"] = pd.to_datetime(df["data"])
    df["cotacao_venda"] = 5.0
    df["market_price_brl"] = df["market_price"] * 5.0
    return df


def _grupo(group_id, sigla, a_partir_de=None):
    g = fato_df(group_id)
    g["sigla"] = sigla
    return g if a_partir_de is None else g[g.data >= a_partir_de]


def test_pergunta2_indice_base_100_e_ignora_cases_de_atacado():
    caro = fato_df(1)
    caro = caro[caro.product_id == 1000].assign(product_id=1001, categoria_selado="booster box case",
                                                 nome="X Booster Box Case", market_price=1000.0)
    d = analytics.pergunta2(_df(_grupo(1, "TST"), caro.assign(sigla="TST")), 1)
    assert abs(d.iloc[0, 1] - 100) < 1e-9 and abs(d.iloc[0, 2] - 100) < 1e-9
    # selado e cartas sobem 1% ao dia => 105 no 6º dia; o case parado em US$ 1000 não pode puxar a média
    assert abs(d.iloc[-1, 1] - 105) < 1e-6 and abs(d.iloc[-1, 2] - 105) < 1e-6


def test_pergunta3_usa_janela_comum_e_exclui_code_card():
    a = _grupo(1, "AAA")
    b = _grupo(2, "BBB", a_partir_de=DIAS[2])  # começou 2 dias depois
    v, ptax = analytics.pergunta3(_df(a, b))
    assert v.data.min() == pd.Timestamp(DIAS[2])  # base = 1º dia em que as duas já tinham coleta
    assert (v.groupby("sigla").indice.first() == 100).all() and abs(ptax.indice.iloc[0] - 100) < 1e-9
    # 12 cartas somam US$ 288 no dia 1; no dia 3 (+2%) e em reais (x5): 288 * 1,02 * 5. O Code Card (US$ 999) não entra
    primeiro = v[(v.sigla == "AAA") & (v.data == pd.Timestamp(DIAS[2]))].valor.iloc[0]
    assert abs(primeiro - 288 * 1.02 * 5) < 1e-6


def test_pergunta4_participacao_soma_100_e_cartas_para_80pct():
    share, n80 = analytics.pergunta4(_df(_grupo(1, "TST")))
    assert abs(share.participacao.sum() - 1) < 1e-9
    # valores 46,42,38,34,30,26,22,...: as 7 maiores passam de 80% de 288
    assert n80.iloc[0].cartas_para_80pct == 7 and n80.iloc[0].total_cartas == 12


def test_pergunta5_so_cartas_acima_de_5_dolares_no_primeiro_dia():
    r = analytics.pergunta5(_df(_grupo(1, "TST")))
    assert len(r) == 11  # preços 46..6 passam de US$ 5; a de US$ 2 e o Code Card ficam de fora
    assert (abs(r.retorno - 0.05) < 1e-3).all() and (r.volatilidade > 0).all()
    assert "Code Card" not in set(r.nome)


def test_pergunta5_vazia_com_menos_de_3_dias():
    g = _grupo(1, "TST")
    g = g[g.data <= DIAS[1]]
    assert analytics.pergunta5(_df(g)).empty


def test_colecao_recem_chegada_nao_encolhe_a_janela_da_turma():
    a = _grupo(1, "AAA")
    nova = _grupo(2, "NEW", a_partir_de=DIAS[5])  # só 1 dia de coleta
    v, _ = analytics.pergunta3(_df(a, nova))
    assert v.data.min() == pd.Timestamp(DIAS[0]) and set(v.sigla) == {"AAA"}
    assert not analytics.pergunta5(_df(a, nova)).empty
