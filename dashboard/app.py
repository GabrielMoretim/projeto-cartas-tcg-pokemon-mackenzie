"""Dashboard Streamlit: cartas Pokémon como ativo de coleção (cinco perguntas + desafio da carteira)."""
import sys
from contextlib import contextmanager
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402
import plotly.express as px  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

import visual as vz  # noqa: E402
from tcg import analytics, carteira, config, gold  # noqa: E402
from tcg.store import get_store  # noqa: E402

st.set_page_config(page_title="Cartas Pokémon como ativo", page_icon="🃏", layout="wide")
vz.aplicar()

GID = config.group_id()
NOME_COMPLETO, SIGLA, _ = config.COLECOES[GID]
SERIE, _, TITULO = NOME_COMPLETO.partition(": ")
TITULO = TITULO or NOME_COMPLETO


@st.cache_data(show_spinner="Lendo o gold...")
def dados():
    con = gold.abrir_gold()
    try:
        return gold.carregar_fato(con), gold.carregar_cambio(con)
    finally:
        con.close()


@st.cache_data(show_spinner="Lendo as carteiras da turma...")
def carteiras_turma():
    try:
        import duckdb

        store = get_store()
        con = duckdb.connect()
        store.setup_duckdb(con)
        df = con.execute(f"SELECT * FROM read_parquet('{store.uri('gold_turma/carteira/*/carteira.parquet')}', "
                         "union_by_name=true, hive_partitioning=false)").df()
        df["data"] = pd.to_datetime(df["data"])
        return df
    except Exception:
        return None


@contextmanager
def aba(tab):
    """Um erro numa aba não derruba as outras: aparece só dentro dela."""
    with tab:
        try:
            yield
        except Exception as e:  # noqa: BLE001
            st.error(f"Esta aba não pôde ser calculada: {e}")


def mostrar(fig, n_dias=None):
    if n_dias is not None:
        vz.eixo_data(fig, n_dias)
    try:
        st.plotly_chart(fig, theme=None, width="stretch")
    except (TypeError, ValueError):  # versões antigas do Streamlit não conhecem width="stretch"
        st.plotly_chart(fig, theme=None, use_container_width=True)


# ------------------------------------------------------------------ barra lateral
with st.sidebar:
    st.markdown(f'<div class="marca">Cartas como ativo</div><div class="marca-sub">{NOME_COMPLETO}</div>',
                unsafe_allow_html=True)
    moeda = st.radio("Moeda", ["Reais (R$)", "Dólar (US$)"])
    brl = moeda.startswith("Reais")
    taxa = st.radio("Taxa de venda na carteira", [config.TAXA_VENDA, 0.0],
                    format_func=lambda x: f"{x:.0%} do marketplace" if x else "sem taxa")
    if st.button("Atualizar dados do lake"):
        gold.build_gold(get_store(), GID, exportar=False)
        st.cache_data.clear()
        st.rerun()

try:
    fato, cambio = dados()
except Exception as e:  # noqa: BLE001
    st.error(f"Não encontrei o gold ({e}). Rode `python -m tcg rebuild` e recarregue a página.")
    st.stop()

own = fato[fato.group_id == GID]
dmin, dmax = own.data.min(), own.data.max()
n_dias = int((dmax - dmin).days) + 1
SIGLAS = {int(g): s for g, s in fato.drop_duplicates("group_id")[["group_id", "sigla"]].itertuples(index=False)}
_dias = fato.groupby("sigla").data.nunique()
NOVAS = ", ".join(sorted(_dias[_dias < analytics.MIN_DIAS_COMPARACAO].index))
NOTA_NOVAS = (f'<div class="leitura">Ainda sem histórico para entrar na comparação (menos de '
              f'{analytics.MIN_DIAS_COMPARACAO} dias de coleta): <b>{NOVAS}</b>.</div>') if NOVAS else ""

# ------------------------------------------------------------------ indicadores do topo
cartas_ult = analytics.um_acabamento_por_produto(analytics.so_cartas(own))
cartas_ult = cartas_ult[cartas_ult.data == cartas_ult.data.max()].dropna(subset=["market_price"])
top3 = cartas_ult.nlargest(3, "market_price")

valores = analytics._valor_colecao(own, brl)
cart, comp = None, {}
try:
    cart, comp = carteira.calcular(own, cambio, GID, taxa_venda=config.TAXA_VENDA)
except Exception:  # noqa: BLE001
    pass

kpis = []
if not valores.empty:
    v0, v1 = valores.valor.iloc[0], valores.valor.iloc[-1]
    kpis.append({"rotulo": "Valor da coleção (1 exemplar de cada carta)", "valor": vz.moeda(v1, brl),
                 "delta": f"{'▲' if v1 >= v0 else '▼'} {vz.pct(v1 / v0 - 1)} desde {dmin:%d/%m}", "cls": vz.cor(v1 / v0 - 1)})
cb = cambio[cambio.data >= dmin].dropna(subset=["cotacao_venda"])
if not cb.empty:
    c0, c1 = cb.cotacao_venda.iloc[0], cb.cotacao_venda.iloc[-1]
    kpis.append({"rotulo": "Dólar (PTAX de venda)", "valor": vz.moeda(c1), "cls": vz.cor(c1 / c0 - 1),
                 "delta": f"{'▲' if c1 >= c0 else '▼'} {vz.pct(c1 / c0 - 1)} desde {cb.data.iloc[0]:%d/%m}"})
if len(top3):
    t = top3.iloc[0]
    kpis.append({"rotulo": "Carta mais valiosa", "valor": vz.moeda(t.market_price_brl if brl else t.market_price, brl),
                 "delta": t.nome, "cls": "nz"})
if cart is not None:
    fim = cart[(cart.taxa_venda == taxa) & (cart.data == cart.data.max())].set_index("carteira").retorno_acumulado
    melhor = fim.idxmax()
    kpis.append({"rotulo": "Melhor carteira de R$ 1.000", "valor": vz.CART_NOME[melhor], "cls": vz.cor(fim[melhor]),
                 "delta": f"{vz.pct(fim[melhor])} em {n_dias} dias"})

nota = (f"A série tem {n_dias} dia(s): os números descrevem o início do período e ainda dizem pouco sobre tendência."
        if n_dias < 5 else "")
st.markdown(vz.hero(
    TITULO, f"{SERIE} · lançada em {config.COLECOES[GID][2]:%d/%m/%Y}",
    f"Preços do TCGplayer convertidos pela PTAX do dia, de {dmin:%d/%m} a {dmax:%d/%m/%Y}, "
    f"com {fato.group_id.nunique()} coleções da turma para comparar.",
    list(top3.image_url), nota), unsafe_allow_html=True)
if kpis:
    st.markdown(vz.banda(kpis), unsafe_allow_html=True)

t1, t2, t3, t4, t5, t6, t7, t8 = st.tabs(["Valorização", "Selado × cartas", "Coleções", "Concentração",
                                      "Risco × retorno", "Carteira de R$ 1.000", "Placar da turma", "Limites do dado"])

# ------------------------------------------------------------------ 1
with aba(t1):
    st.markdown("### Quais cartas mais valorizaram e quais mais desvalorizaram?")
    st.markdown('<div class="leitura">Só cartas acima de US$ 1 no primeiro dia. Em reais, a variação soma o efeito '
                'da carta, o do câmbio e o cruzado entre os dois.</div>', unsafe_allow_html=True)
    top, bottom = analytics.pergunta1(fato, GID, brl)
    st.markdown("#### Maiores altas")
    st.markdown(vz.galeria_variacao(top.head(10), brl), unsafe_allow_html=True)
    st.markdown("#### Maiores quedas")
    st.markdown(vz.galeria_variacao(bottom.head(10), brl), unsafe_allow_html=True)

# ------------------------------------------------------------------ 2
with aba(t2):
    st.markdown("### O selado guardou valor melhor que as cartas avulsas?")
    d = analytics.pergunta2(fato, GID, brl)
    if len(d) < 2:
        st.info("Precisa de pelo menos 2 dias de coleta para montar o índice.")
    elif d.shape[1] < 3:
        st.info("Faltam selados ou cartas de raridade alta nesta coleção (revise RARIDADES_ALTAS).")
    else:
        a, b = d.columns[1], d.columns[2]
        st.markdown(f'<div class="leitura">Base 100 no primeiro dia. Hoje: {a} em <b>{d[a].iloc[-1]:.1f}</b> e '
                    f'{b} em <b>{d[b].iloc[-1]:.1f}</b>.</div>', unsafe_allow_html=True)
        fig = px.line(d.melt("data", var_name="Índice", value_name="Base 100"), x="data", y="Base 100", color="Índice",
                      color_discrete_map={a: vz.OURO, b: "#9B7BFF"}, markers=True)
        fig.update_traces(line_width=3)
        mostrar(fig, n_dias)

# ------------------------------------------------------------------ 3
with aba(t3):
    st.markdown("### Qual coleção da turma valorizou mais no período?")
    v, ptax = analytics.pergunta3(fato, brl)
    if NOTA_NOVAS:
        st.markdown(NOTA_NOVAS, unsafe_allow_html=True)
    if v.empty or v.data.nunique() < 2:
        st.info("Precisa de pelo menos 2 dias na janela comum da turma. "
                f"Coleções na comparação: {', '.join(sorted(v.sigla.unique())) or 'nenhuma'}.")
    else:
        ult = v.sort_values("data").groupby("sigla").tail(1).sort_values("indice", ascending=False)
        ranking = " · ".join(f"<b>{r.sigla}</b> {r.indice - 100:+.1f}%".replace(".", ",") for r in ult.itertuples())
        st.markdown(f'<div class="leitura">Índice base 100 no primeiro dia em comum. Último valor de cada coleção: {ranking}.</div>',
                    unsafe_allow_html=True)
        outras = [s for s in sorted(v.sigla.unique()) if s != SIGLA]
        mapa = {s: vz.OUTRAS[i % len(vz.OUTRAS)] for i, s in enumerate(outras)}
        mapa[SIGLA] = vz.OURO
        fig = px.line(v, x="data", y="indice", color="sigla", color_discrete_map=mapa, markers=True)
        fig.update_traces(line_width=2)
        fig.update_traces(line_width=5, selector=dict(name=SIGLA))
        if brl:
            fig.add_trace(go.Scatter(x=ptax.data, y=ptax.indice, name="PTAX", line=dict(color="#E8ECFF", dash="dot", width=2)))
        fig.update_yaxes(title="Índice (base 100)")
        mostrar(fig, n_dias)

# ------------------------------------------------------------------ 4
with aba(t4):
    st.markdown("### Onde está concentrado o valor de cada coleção?")
    share, n80 = analytics.pergunta4(fato, brl)
    ordem = [r for r in vz.RAR_COR if r in set(share.raridade)] + sorted(set(share.raridade) - set(vz.RAR_COR))
    fig = px.bar(share, x="sigla", y="participacao", color="raridade", color_discrete_map=vz.RAR_COR,
                 category_orders={"raridade": ordem})
    fig.update_layout(barmode="stack", hovermode="closest", bargap=0.35)
    fig.update_yaxes(tickformat=".0%", title="")
    fig.update_xaxes(title="")
    c1, c2 = st.columns([3, 1])
    with c1:
        mostrar(fig)
    with c2:
        st.markdown("#### Cartas que somam 80% do valor")
        st.markdown(vz.tabela(["Coleção", "Cartas", "de"],
                              [[f"<b>{r.sigla}</b>", str(r.cartas_para_80pct), str(r.total_cartas)] for r in n80.itertuples()]),
                    unsafe_allow_html=True)

# ------------------------------------------------------------------ 5
with aba(t5):
    st.markdown("### Quais cartas deram mais retorno para o risco?")
    r = analytics.pergunta5(fato, brl)
    if NOTA_NOVAS:
        st.markdown(NOTA_NOVAS, unsafe_allow_html=True)
    if r.empty:
        st.info("Precisa de pelo menos 3 dias na janela comum da turma. Quando a série chegar lá, esta aba mostra "
                "cada carta acima de US$ 5 como um ponto: retorno no eixo vertical, volatilidade diária no horizontal.")
    else:
        outras = [s for s in sorted(r.sigla.unique()) if s != SIGLA]
        mapa = {s: vz.OUTRAS[i % len(vz.OUTRAS)] for i, s in enumerate(outras)}
        mapa[SIGLA] = vz.OURO
        fig = px.scatter(r, x="volatilidade", y="retorno", color="sigla", color_discrete_map=mapa, hover_name="nome",
                         hover_data={"raridade": True, "sigla": False})
        fig.update_traces(marker=dict(size=10, opacity=0.85, line=dict(width=0)))
        fig.update_layout(xaxis_tickformat=".1%", yaxis_tickformat=".0%", hovermode="closest")
        fig.update_xaxes(title="Volatilidade diária")
        fig.update_yaxes(title="Retorno no período")
        mostrar(fig)
        sel = st.selectbox("Ver carta", r.sort_values("retorno", ascending=False).nome.unique())
        linha = r[r.nome == sel].iloc[0]
        st.markdown(vz.painel_carta(linha.image_url, sel, [
            f"{linha.sigla} · {linha.raridade}", f"Retorno no período: {vz.pct(linha.retorno)}",
            f"Volatilidade diária: {linha.volatilidade * 100:.2f}%".replace(".", ",")], linha.url), unsafe_allow_html=True)

# ------------------------------------------------------------------ carteira
with aba(t6):
    st.markdown("### R$ 1.000 em cartas e selados contra dólar e CDI")
    if cart is None:
        raise RuntimeError("não foi possível calcular a carteira com os dados atuais")
    c = cart[cart.taxa_venda == taxa]
    st.markdown('<div class="leitura">Valor de liquidação por dia: o que você receberia em reais se vendesse tudo, '
                'já descontada a taxa do marketplace e usando a PTAX de compra.</div>', unsafe_allow_html=True)
    if c.data.nunique() < 2:
        st.info("Com 1 dia de coleta ainda não há evolução para desenhar; a tabela abaixo mostra o dia 1.")
    else:
        fig = px.line(c, x="data", y="valor_brl", color="carteira", color_discrete_map=vz.CART_COR)
        fig.for_each_trace(lambda t: t.update(name=vz.CART_NOME[t.name], line_width=3 if t.name != "cdi" else 2,
                                              line_dash="dot" if t.name == "cdi" else "solid"))
        fig.update_yaxes(title="R$")
        mostrar(fig, n_dias)
    m = carteira.metricas(cart, taxa)
    st.markdown(vz.tabela(
        ["Carteira", "Retorno acumulado", "Perda máxima", "Excesso sobre o CDI", "Dias com preço carregado"],
        [[vz.rotulo_carteira(x.carteira), vz.valor_colorido(x.retorno_acumulado), vz.valor_colorido(x.perda_maxima),
          vz.valor_colorido(x.excesso_sobre_cdi), str(x.dias_preco_carregado)] for x in m.itertuples()]),
        unsafe_allow_html=True)

    imagens = {int(p.product_id): (p.image_url, p.url) for p in own.drop_duplicates("product_id").itertuples()}
    st.markdown("#### O que a carteira comprou no primeiro dia")
    for chave in ("selado", "cesta_raras", "propria"):
        info = comp.get(chave)
        if not info:
            continue
        st.markdown(f'**{vz.CART_NOME[chave]}** · {info["regra"]} · sobra em caixa {vz.moeda(info["caixa_inicial"])}')
        st.markdown(vz.galeria_carteira(info["itens"], imagens), unsafe_allow_html=True)


# ------------------------------------------------------------------ placar da turma
with aba(t7):
    st.markdown("### Placar da turma")
    turma = carteiras_turma()
    if turma is None or turma.empty:
        st.info("Ainda não há carteiras da turma em gold_turma/carteira/.")
    else:
        modo = st.radio("Como comparar", ["Mesma janela para todas as coleções", "Desde o início de cada coleção"],
                        horizontal=True)
        p = analytics.placar_janela(turma, taxa, comum=modo.startswith("Mesma"), preferir=GID)
        ret = p["retornos"]

        def sig(g):
            return SIGLAS.get(int(g)) or config.COLECOES.get(int(g), ("", f"#{int(g)}"))[1]

        def rotulo(g):
            return sig(g) + (" (você)" if int(g) == GID else "")

        def contagem(a, b):
            return f"{a} de {b}" if a is not None else "—"

        if p["fora"]:
            st.markdown(f'<div class="leitura">Ainda sem histórico para entrar (menos de {analytics.MIN_DIAS_COMPARACAO} '
                        f'dias de carteira): <b>{", ".join(sig(g) for g in p["fora"])}</b>.</div>', unsafe_allow_html=True)
        if ret.empty:
            st.info("Ainda não há uma janela de pelo menos 3 dias que as coleções tenham em comum. Tente a opção de comparar desde o início de cada coleção.")
        else:
            mp = p["menor_perda_maxima"]
            st.markdown(vz.banda([
                {"rotulo": "Selado ganhou do CDI", "valor": contagem(p["selado_ganhou_do_cdi"], p["selado_comparaveis"])},
                {"rotulo": "Cesta ganhou do dólar", "valor": contagem(p["cesta_ganhou_do_dolar"], p["cesta_comparaveis"])},
                {"rotulo": "Menor perda máxima", "valor": sig(mp[0]) if mp else "—",
                 "delta": vz.CART_NOME.get(mp[1], mp[1]) if mp else ""},
                {"rotulo": "Coleções comparadas", "valor": str(p["colecoes"])}]), unsafe_allow_html=True)
            if p["janela"]:
                ini, fim = p["janela"]
                st.markdown(f'<div class="leitura">Todas as coleções medidas entre <b>{ini:%d/%m}</b> e <b>{fim:%d/%m}</b>, '
                            f'a partir do valor de liquidação de cada carteira em {ini:%d/%m}.</div>', unsafe_allow_html=True)
                if p["fora_janela"]:
                    st.markdown(f'<div class="leitura">Ficaram fora desta janela (começaram depois ou pararam de '
                                f'atualizar antes): <b>{", ".join(sig(g) for g in p["fora_janela"])}</b>.</div>',
                                unsafe_allow_html=True)
            else:
                st.markdown('<div class="leitura">Cada coleção é medida do próprio primeiro dia até o último. Quem começou '
                            'em dias diferentes não é diretamente comparável: prefira a mesma janela.</div>',
                            unsafe_allow_html=True)

            if p["ignoradas"]:
                st.caption("Nomes de carteira fora do contrato foram ignorados: " + ", ".join(p["ignoradas"]) + ".")
            cols = [k for k in vz.CART_NOME if k in ret.columns]
            cartas = [k for k in ("selado", "cesta_raras", "propria") if k in ret.columns]
            ordem_ids = list(ret[cartas].max(axis=1).sort_values(ascending=False).index) if cartas else list(ret.index)
            ordem = [rotulo(g) for g in ordem_ids]

            longo = ret.reset_index().melt(id_vars="group_id", var_name="carteira", value_name="retorno").dropna()
            longo["colecao"] = longo.group_id.map(rotulo)
            fig = px.bar(longo, x="colecao", y="retorno", color="carteira", barmode="group",
                         color_discrete_map=vz.CART_COR,
                         category_orders={"colecao": ordem, "carteira": list(vz.CART_NOME)})
            fig.for_each_trace(lambda t: t.update(name=vz.CART_NOME.get(t.name, t.name)))
            fig.update_traces(hovertemplate="<b>%{x}</b><br>%{y:.2%}<extra>%{fullData.name}</extra>")
            fig.update_layout(hovermode="closest", bargap=0.25, legend_title_text="")
            fig.update_yaxes(tickformat=".1%", title="Retorno no período")
            fig.update_xaxes(title="")
            mostrar(fig)

            st.markdown("#### Retorno acumulado")
            st.markdown(vz.tabela(
                ["Coleção"] + [vz.CART_NOME[k] for k in cols],
                [[f"<b>{rotulo(g)}</b>"] + [vz.valor_colorido(ret.loc[g, k]) if pd.notna(ret.loc[g, k]) else "—"
                                            for k in cols] for g in ordem_ids]), unsafe_allow_html=True)

            def vence(a, b):
                if pd.isna(a) or pd.isna(b):
                    return "—"
                if abs(a - b) < 1e-6:
                    return '<span class="nz" title="igual: a carteira ficou em caixa">＝</span>'
                return '<span class="up">✔</span>' if a > b else '<span class="dn">✘</span>'

            pares = [("selado", "cdi", "Selado × CDI"), ("cesta_raras", "dolar", "Cesta × dólar"),
                     ("propria", "cdi", "Própria × CDI"), ("propria", "dolar", "Própria × dólar")]
            pares = [x for x in pares if x[0] in ret.columns and x[1] in ret.columns]
            st.markdown("#### Quem ganhou de quem")
            st.markdown(vz.tabela(
                ["Coleção"] + [x[2] for x in pares],
                [[f"<b>{rotulo(g)}</b>"] + [vence(ret.loc[g, a], ret.loc[g, b]) for a, b, _ in pares]
                 for g in ordem_ids]), unsafe_allow_html=True)
            st.caption("✔ ganhou · ✘ perdeu · ＝ empate: a carteira ficou toda em caixa, o que acontece quando a "
                       "unidade inteira não cabe no orçamento.")

            dd = p["perda_maxima"]
            st.markdown("#### Perda máxima no período")
            st.markdown(vz.tabela(
                ["Coleção"] + [vz.CART_NOME[k] for k in cols],
                [[f"<b>{rotulo(g)}</b>"] + [vz.valor_colorido(dd.loc[g, k]) if pd.notna(dd.loc[g, k]) else "—"
                                            for k in cols] for g in ordem_ids]), unsafe_allow_html=True)

# ------------------------------------------------------------------ limites
with aba(t8):
    st.markdown("### O que este dashboard não diz")
    st.markdown("""
- O `market_price` do TCGplayer vem de vendas recentes nos EUA, em dólar, sem separar a condição da carta. Não inclui frete, taxas nem o preço praticado no Brasil.
- A PTAX é uma taxa de referência. Cartão internacional paga outra cotação, com spread e IOF.
- O CDI entra sem imposto de renda e sem taxas de corretora.
- A série tem poucas semanas: ela descreve o que aconteceu, **não prevê** e não recomenda compra.
- Dias sem coleta são lacunas explicadas no README; nada é inventado.
""")
