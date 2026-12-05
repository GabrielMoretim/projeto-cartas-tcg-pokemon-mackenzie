import pandas as pd

from helpers import fato_df
from tcg import analytics


def test_decomposicao_carta_cambio_cruzado():
    """Exemplo da página: carta +10%, dólar +5% => +15,5% em reais (10% + 5% + 0,5%)."""
    df = pd.DataFrame([
        dict(data=pd.Timestamp("2026-10-01"), group_id=1, sigla="T", product_id=1, acabamento="Normal",
             market_price=100.0, cotacao_venda=5.00, tipo_produto="carta", raridade="Ultra Rare",
             nome="X", image_url="", url=""),
        dict(data=pd.Timestamp("2026-10-02"), group_id=1, sigla="T", product_id=1, acabamento="Normal",
             market_price=110.0, cotacao_venda=5.25, tipo_produto="carta", raridade="Ultra Rare",
             nome="X", image_url="", url=""),
    ])
    top, _ = analytics.pergunta1(df, 1)
    r = top.iloc[0]
    assert abs(r.efeito_carta - 0.10) < 1e-12 and abs(r.efeito_cambio - 0.05) < 1e-12
    assert abs(r.efeito_cruzado - 0.005) < 1e-12
    assert abs(r.variacao_brl - 0.155) < 1e-12
    assert abs(r.preco_ini_brl - 500) < 1e-9 and abs(r.preco_fim_brl - 577.5) < 1e-9


def test_pergunta1_filtro_de_preco_minimo_em_dolar():
    df = fato_df()
    df["cotacao_venda"] = 5.0
    top, bottom = analytics.pergunta1(df, 1, min_usd=1.0)
    assert 900 not in set(top.product_id) | set(bottom.product_id)  # Code Card fora
    assert (top.p0 > 1.0).all()


def test_nulo_nao_vira_zero():
    df = fato_df()
    df["cotacao_venda"] = 5.0
    df.loc[(df.product_id == 1) & (df.data == df.data.max()), "market_price"] = None
    top, bottom = analytics.pergunta1(df, 1)
    assert 1 not in set(top.product_id) | set(bottom.product_id)


def _cart(group_id, selado_fim, taxa_dolar_cdi):
    """Duas datas: 1.000 no dia 1 e o valor final no dia 2, para cada carteira."""
    linhas = []
    for nome, fim, taxa in (("selado", selado_fim, 0.15), ("cdi", 1001.0, taxa_dolar_cdi), ("dolar", 990.0, taxa_dolar_cdi),
                            ("cesta_raras", 995.0, 0.15)):
        for d, v in ((pd.Timestamp("2026-11-26"), 1000.0), (pd.Timestamp("2026-11-27"), fim)):
            linhas.append(dict(data=d, group_id=group_id, carteira=nome, valor_brl=v,
                               retorno_acumulado=v / 1000 - 1, taxa_venda=taxa))
    return pd.DataFrame(linhas)


def test_placar_aceita_dolar_e_cdi_com_qualquer_taxa():
    """Colega que gravou dolar/cdi com taxa 0 não pode ser descartado do placar."""
    cart = pd.concat([_cart(1, 1010.0, 0.15), _cart(2, 1000.5, 0.0), _cart(3, 990.0, 0.0)])
    p = analytics.placar(cart, taxa=0.15)
    assert p["selado_comparaveis"] == 3 and p["selado_ganhou_do_cdi"] == 1  # só a coleção 1 (1010 > 1001)
    assert p["cesta_comparaveis"] == 3 and p["cesta_ganhou_do_dolar"] == 3  # 995 > 990 em todas


def test_placar_ignora_colecao_sem_a_carteira_comparada():
    cart = pd.concat([_cart(1, 1010.0, 0.15), _cart(2, 1010.0, 0.15)])
    cart = cart[~((cart.group_id == 2) & (cart.carteira == "cdi"))]
    p = analytics.placar(cart, taxa=0.15)
    assert p["selado_comparaveis"] == 1 and p["colecoes"] == 2


def _serie(gid, inicio, selado):
    """Série diária de valor de liquidação: o selado segue `selado`, as demais carteiras ficam em 1.000."""
    dias = pd.date_range(inicio, periods=len(selado), freq="D")
    n, linhas = len(selado), []
    for nome, vals, taxa in (("selado", selado, 0.15), ("cesta_raras", [1000.0] * n, 0.15),
                             ("propria", [1000.0] * n, 0.15), ("dolar", [1000.0] * n, 0.0), ("cdi", [1000.0] * n, 0.0)):
        for d, v in zip(dias, vals):
            linhas.append(dict(data=d, group_id=gid, carteira=nome, valor_brl=float(v),
                               retorno_acumulado=v / 1000 - 1, taxa_venda=taxa))
    return pd.DataFrame(linhas)


def test_placar_janela_comum_mede_todos_entre_os_mesmos_dias():
    a = _serie(1, "2026-11-26", [1000, 1050, 1100, 1100, 1100, 1210])
    b = _serie(2, "2026-11-28", [1000, 1000, 1000, 1030])  # começou 2 dias depois
    cart = pd.concat([a, b])
    p = analytics.placar_janela(cart, taxa=0.15, comum=True)
    ini, fim = p["janela"]
    assert ini == pd.Timestamp("2026-11-28") and fim == pd.Timestamp("2026-12-01")
    assert abs(p["retornos"].loc[1, "selado"] - 0.10) < 1e-9  # 1210 / 1100 - 1, e não 21% desde o próprio início
    assert abs(p["retornos"].loc[2, "selado"] - 0.03) < 1e-9
    assert p["selado_ganhou_do_cdi"] == 2 and p["selado_comparaveis"] == 2
    inteiro = analytics.placar_janela(cart, taxa=0.15, comum=False)
    assert inteiro["janela"] is None and abs(inteiro["retornos"].loc[1, "selado"] - 0.21) < 1e-9


def test_placar_janela_deixa_de_fora_colecao_com_menos_de_3_dias():
    a = _serie(1, "2026-11-26", [1000, 1010, 1020, 1030])
    nova = _serie(2, "2026-11-29", [1000, 1100])
    p = analytics.placar_janela(pd.concat([a, nova]), taxa=0.15)
    assert p["fora"] == [2] and list(p["retornos"].index) == [1]


def test_placar_janela_ignora_colecao_que_parou_de_atualizar():
    a = _serie(1, "2026-11-26", [1000, 1010, 1020, 1030, 1040, 1050, 1060])  # até 02/12
    b = _serie(2, "2026-11-26", [1000, 1005, 1010, 1015, 1020, 1025, 1030])
    parada = _serie(3, "2026-11-26", [1000, 1001, 1002, 1003])  # parou em 29/11
    p = analytics.placar_janela(pd.concat([a, b, parada]), taxa=0.15)
    assert p["janela"] == (pd.Timestamp("2026-11-26"), pd.Timestamp("2026-12-02"))
    assert list(p["retornos"].index) == [1, 2] and p["fora_janela"] == [3]


def test_placar_janela_nao_fica_vazio_com_uma_parada_e_uma_recem_chegada():
    a = _serie(1, "2026-11-26", [1000, 1010, 1020, 1030, 1040, 1050, 1060, 1070])  # 26/11 a 03/12
    b = _serie(2, "2026-11-27", [1000, 1005, 1010, 1015, 1020, 1025, 1030])
    parada = _serie(3, "2026-11-26", [1000, 1001, 1002, 1003, 1004])  # parou em 30/11
    nova = _serie(4, "2026-12-01", [1000, 1010, 1020])  # 3 dias, chegou depois
    p = analytics.placar_janela(pd.concat([a, b, parada, nova]), taxa=0.15)
    assert not p["retornos"].empty and p["janela"] is not None and p["colecoes"] >= 2


def test_placar_janela_ignora_carteira_fora_do_contrato():
    a = _serie(1, "2026-11-26", [1000, 1010, 1020, 1030])
    extra = a[a.carteira == "propria"].assign(carteira="PPP")
    p = analytics.placar_janela(pd.concat([a, extra]), taxa=0.15)
    assert p["ignoradas"] == ["PPP"] and "PPP" not in p["retornos"].columns


def test_placar_janela_prioriza_a_colecao_do_aluno():
    # três coleções antigas dão a maior área (15 dias x 3); a do aluno começou depois e precisa entrar
    antigas = [_serie(g, "2026-11-17", [1000 + k for k in range(15)]) for g in (1, 2, 3)]  # 17/11 a 01/12
    aluno = _serie(9, "2026-11-26", [1000 + k for k in range(8)])  # 26/11 a 03/12
    cart = pd.concat(antigas + [aluno])
    sem = analytics.placar_janela(cart, taxa=0.15)
    assert 9 in sem["fora_janela"]  # sem prioridade o aluno fica de fora, como no placar de 03/12
    com = analytics.placar_janela(cart, taxa=0.15, preferir=9)
    assert 9 in com["retornos"].index and com["janela"] is not None
