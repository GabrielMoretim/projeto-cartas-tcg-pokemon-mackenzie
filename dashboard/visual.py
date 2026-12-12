"""Identidade visual do dashboard: CSS, tema do Plotly e blocos HTML (galerias, hero, tabelas)."""
from __future__ import annotations

from html import escape

import plotly.graph_objects as go
import plotly.io as pio

PALETA = ["#5CE1E6", "#9B7BFF", "#FF7AC6", "#FFD166", "#3EE6B0", "#FF9F6B", "#7C9CFF"]
OURO, UP, DN, MUTED = "#FFD166", "#3EE6B0", "#FF6B8A", "#8B94BF"
OUTRAS = [c for c in PALETA if c != OURO]  # cores das coleções dos colegas (o ouro é só a minha)

CART_COR = {"selado": "#FFD166", "cesta_raras": "#9B7BFF", "propria": "#FF7AC6", "dolar": "#5CE1E6", "cdi": "#8B94BF"}
CART_NOME = {"selado": "Booster box", "cesta_raras": "Cesta de raras", "propria": "Carteira própria",
             "dolar": "Dólar parado", "cdi": "CDI"}
# Escada de raridade: comuns em azul-acinzentado, raras em cores quentes
RAR_COR = {"Common": "#3A4573", "Uncommon": "#4D5B94", "Rare": "#6F7FBF", "Double Rare": "#5CE1E6",
           "Ultra Rare": "#9B7BFF", "Illustration Rare": "#FF7AC6", "Special Illustration Rare": "#FFD166",
           "Hyper Rare": "#FF9F6B", "Mega Hyper Rare": "#FF6B8A", "Mega Attack Rare": "#3EE6B0",
           "Black White Rare": "#B8F2E6", "ACE SPEC Rare": "#7C9CFF"}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@500;600;700&family=DM+Sans:wght@400;500;700&display=swap');
:root{--bg:#0B1026;--s1:#121936;--s2:#182046;--ln:#263058;--tx:#E8ECFF;--mu:#8B94BF;--up:#3EE6B0;--dn:#FF6B8A;--gold:#FFD166;
--foil:linear-gradient(115deg,#5CE1E6,#9B7BFF 35%,#FF7AC6 65%,#FFD166);}
.stApp{background-color:var(--bg);background-image:radial-gradient(#19214A 1px,transparent 1px);background-size:26px 26px}
html,body,.stApp{font-family:'DM Sans',system-ui,sans-serif}
.stMarkdown,.stMarkdown *,.stCaption,.stCaption *,label *,[data-testid="stWidgetLabel"] *,p,li,td,th{font-family:'DM Sans',system-ui,sans-serif}
h1,h2,h3,h4,.kv,.cx-nome,.marca,.hero h1{font-family:'Chakra Petch','DM Sans',sans-serif!important;letter-spacing:.2px}
h3{font-size:1.45rem!important;margin-top:.4rem!important} h4{font-size:1.05rem!important;color:var(--mu);font-weight:600!important}
.block-container{padding-top:2.2rem;max-width:1240px}
[data-testid="stSidebar"]{background:var(--s1);border-right:1px solid var(--ln)}
.marca{font-size:1.35rem;font-weight:700;line-height:1.1}.marca-sub{color:var(--mu);font-size:.85rem;margin:4px 0 14px}
.stTabs [data-baseweb="tab-list"]{gap:2px;border-bottom:1px solid var(--ln)}
.stTabs button[data-baseweb="tab"]{font-family:'Chakra Petch',sans-serif;font-weight:600;color:var(--mu);padding:10px 16px}
.stTabs button[data-baseweb="tab"] *{font-family:'Chakra Petch',sans-serif!important;font-weight:600}
.stTabs button[data-baseweb="tab"][aria-selected="true"]{color:var(--tx)}
.stTabs [data-baseweb="tab-highlight"]{background:var(--foil)!important;height:3px}
.stTabs [data-baseweb="tab-border"]{background:transparent!important}
.hero{display:grid;grid-template-columns:1.15fr .85fr;gap:24px;align-items:center;padding:6px 0 10px}
.hero .serie{color:var(--mu);font-size:.95rem;margin-bottom:6px}
.hero h1{font-size:clamp(2.4rem,5.4vw,4.2rem);line-height:1;margin:0;font-weight:700}
.hero .sub{color:#B7BFE6;max-width:54ch;margin-top:14px;line-height:1.5}
.hero .nota{margin-top:14px;color:var(--gold);font-size:.9rem}
.mao{position:relative;height:310px;width:100%;max-width:400px;margin-left:auto}
.carta{position:absolute;bottom:0;width:178px;border-radius:12px;box-shadow:0 20px 44px rgba(0,0,0,.6);transform-origin:50% 100%;padding:2px;background:var(--foil)}
.carta img{width:100%;display:block;border-radius:10px}
.carta .brilho{position:absolute;inset:2px;border-radius:10px;pointer-events:none;mix-blend-mode:screen;
background:linear-gradient(115deg,transparent 35%,rgba(255,255,255,.28) 48%,rgba(124,156,255,.22) 56%,transparent 68%);background-size:260% 100%;animation:brilho 7s ease-in-out infinite}
@keyframes brilho{0%{background-position:130% 0}100%{background-position:-130% 0}}
@media (prefers-reduced-motion:reduce){.carta .brilho{animation:none}}
@media (max-width:820px){.hero{grid-template-columns:1fr}.mao{display:none}}
.banda{display:grid;grid-template-columns:repeat(4,1fr);border:1px solid var(--ln);border-radius:12px;background:var(--s1);margin:6px 0 22px}
.banda .k{padding:14px 18px;border-right:1px solid var(--ln);min-width:0}.banda .k:last-child{border-right:none}
.kr{display:block;color:var(--mu);font-size:.82rem}.kv{display:block;font-size:1.55rem;font-weight:700;margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.kd{display:block;font-size:.85rem;margin-top:2px}
@media (max-width:820px){.banda{grid-template-columns:1fr 1fr}.banda .k{border-bottom:1px solid var(--ln)}}
.up{color:var(--up)}.dn{color:var(--dn)}.nz{color:var(--mu)}
.galeria{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:14px;margin:6px 0 22px}
.cx{display:block;text-decoration:none!important;color:var(--tx)!important;background:var(--s1);border:1px solid var(--ln);border-radius:12px;padding:10px;transition:border-color .15s}
.cx:hover{border-color:#5C6BB5}.cx.off{opacity:.45}
.cx-img{position:relative}.cx-img img{width:100%;border-radius:8px;display:block;background:var(--s2);aspect-ratio:5/7;object-fit:cover}
.cx-badge{position:absolute;right:6px;bottom:6px;background:rgba(11,16,38,.92);border:1px solid var(--ln);border-radius:999px;padding:2px 10px;font-weight:700;font-family:'Chakra Petch',sans-serif;font-size:.95rem}
.cx-nome{font-weight:600;margin-top:8px;font-size:1rem;line-height:1.2}.cx-sub{color:var(--mu);font-size:.82rem;margin-top:2px}
.cx-preco{margin-top:6px;font-size:.9rem}.cx-dec{margin-top:4px;font-size:.78rem;color:var(--mu);display:flex;gap:8px;flex-wrap:wrap}
.tb{width:100%;border-collapse:collapse;margin:6px 0 18px}.tb th{color:var(--mu);font-weight:500;text-align:right;padding:8px 12px;border-bottom:1px solid var(--ln);font-size:.85rem}
.tb td{text-align:right;padding:9px 12px;border-bottom:1px solid #1B2350;font-variant-numeric:tabular-nums}
.tb th:first-child,.tb td:first-child{text-align:left}.tb td:first-child{font-weight:600}
.sw{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:8px}
.painel{display:grid;grid-template-columns:200px 1fr;gap:20px;align-items:center;background:var(--s1);border:1px solid var(--ln);border-radius:12px;padding:14px;margin-top:8px}
.painel img{width:100%;border-radius:10px;border:2px solid #7C6BFF}.painel .t{font-family:'Chakra Petch',sans-serif;font-size:1.3rem;font-weight:700}
.leitura{color:#B7BFE6;margin:2px 0 14px}
</style>
"""


def aplicar():
    """Injeta o CSS e registra o tema do Plotly como padrão."""
    import streamlit as st

    st.markdown(CSS, unsafe_allow_html=True)
    eixo = dict(gridcolor="#1C2550", zerolinecolor="#263058", linecolor="#263058", tickfont=dict(color="#8B94BF"), automargin=True)
    t = go.layout.Template()
    t.layout = go.Layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", colorway=PALETA,
        font=dict(family="DM Sans, sans-serif", color="#C9D1F5", size=13), xaxis=eixo, yaxis=eixo,
        legend=dict(orientation="h", y=1.12, x=0, bgcolor="rgba(0,0,0,0)", title=dict(text="")),
        margin=dict(l=16, r=16, t=40, b=16), hovermode="x unified",
        hoverlabel=dict(bgcolor="#121936", bordercolor="#263058", font=dict(color="#E8ECFF")))
    pio.templates["tcg"] = t
    pio.templates.default = "tcg"


def eixo_data(fig, n_dias: int):
    """Rótulos de data (dd/mm), um por dia enquanto a série é curta."""
    fig.update_xaxes(tickformat="%d/%m", dtick=86400000 if n_dias <= 14 else 7 * 86400000, tickangle=0)
    return fig


# ---------------------------------------------------------------- formatação pt-BR
def _num(v: float, casas: int = 2) -> str:
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def moeda(v: float, brl: bool = True) -> str:
    return f"{'R$' if brl else 'US$'} {_num(v)}"


def pct(v: float, casas: int = 1) -> str:
    return f"{v * 100:+.{casas}f}%".replace(".", ",").replace("-", "−")


def cor(v: float) -> str:
    return "up" if v > 1e-9 else "dn" if v < -1e-9 else "nz"


def _e(x) -> str:
    return escape("" if x is None else str(x), quote=True)


# ---------------------------------------------------------------- blocos HTML (sem quebras de linha: o markdown não os interpreta como código)
def hero(titulo: str, serie: str, sub: str, imagens: list[str], nota: str = "") -> str:
    posicoes = [("0px", -9, 1), ("110px", 0, 3), ("220px", 9, 2)]
    ordem = [1, 0, 2]  # a mais valiosa no centro
    cartas = ""
    for k, (esq, rot, z) in zip(ordem, posicoes):
        if k < len(imagens) and imagens[k]:
            cartas += (f'<div class="carta" style="left:{esq};transform:rotate({rot}deg);z-index:{z}">'
                       f'<img src="{_e(imagens[k])}" alt="carta" loading="lazy"/><div class="brilho"></div></div>')
    return (f'<div class="hero"><div><div class="serie">{_e(serie)}</div><h1>{_e(titulo)}</h1>'
            f'<div class="sub">{_e(sub)}</div>' + (f'<div class="nota">{_e(nota)}</div>' if nota else "")
            + f'</div><div class="mao">{cartas}</div></div>')


def banda(kpis: list[dict]) -> str:
    itens = "".join(
        f'<div class="k"><span class="kr">{_e(k["rotulo"])}</span><span class="kv">{_e(k["valor"])}</span>'
        + (f'<span class="kd {k.get("cls", "nz")}">{_e(k["delta"])}</span>' if k.get("delta") else "") + "</div>"
        for k in kpis)
    return f'<div class="banda">{itens}</div>'


def galeria_variacao(df, brl: bool) -> str:
    itens = ""
    for r in df.itertuples():
        principal = r.variacao_brl if brl else r.efeito_carta
        ini, fim = (r.preco_ini_brl, r.preco_fim_brl) if brl else (r.p0, r.p1)
        dec = (f'<span>carta <b class="{cor(r.efeito_carta)}">{pct(r.efeito_carta)}</b></span>'
               f'<span>câmbio <b class="{cor(r.efeito_cambio)}">{pct(r.efeito_cambio)}</b></span>'
               f'<span>cruzado <b class="{cor(r.efeito_cruzado)}">{pct(r.efeito_cruzado)}</b></span>') if brl else ""
        itens += (f'<a class="cx" href="{_e(r.url)}" target="_blank" rel="noopener"><div class="cx-img">'
                  f'<img src="{_e(r.image_url)}" alt="{_e(r.nome)}" loading="lazy"/>'
                  f'<span class="cx-badge {cor(principal)}">{pct(principal)}</span></div>'
                  f'<div class="cx-nome">{_e(r.nome)}</div><div class="cx-sub">{_e(r.raridade)} · {_e(r.acabamento)}</div>'
                  f'<div class="cx-preco">{moeda(ini, brl)} → <b>{moeda(fim, brl)}</b></div><div class="cx-dec">{dec}</div></a>')
    return f'<div class="galeria">{itens}</div>'


def galeria_carteira(itens: list[dict], imagens: dict) -> str:
    html = ""
    for i in itens:
        img, url = imagens.get(i["product_id"], ("", ""))
        comprou = i["unidades"] > 0
        legenda = (f'{i["unidades"]}× · {moeda(i["preco_brl"])}' if comprou
                   else f'não comprada · custa {moeda(i["preco_brl"])}')
        html += (f'<a class="cx {"" if comprou else "off"}" href="{_e(url)}" target="_blank" rel="noopener">'
                 f'<div class="cx-img"><img src="{_e(img)}" alt="{_e(i["nome"])}" loading="lazy"/></div>'
                 f'<div class="cx-nome">{_e(i["nome"])}</div><div class="cx-preco">{legenda}</div></a>')
    return f'<div class="galeria">{html}</div>'


def tabela(colunas: list[str], linhas: list[list[str]]) -> str:
    cab = "".join(f"<th>{_e(c)}</th>" for c in colunas)
    corpo = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>" for l in linhas)
    return f'<table class="tb"><thead><tr>{cab}</tr></thead><tbody>{corpo}</tbody></table>'


def valor_colorido(v: float, casas: int = 2) -> str:
    return f'<span class="{cor(v)}">{pct(v, casas)}</span>'


def rotulo_carteira(chave: str) -> str:
    return f'<span class="sw" style="background:{CART_COR.get(chave, MUTED)}"></span>{_e(CART_NOME.get(chave, chave))}'


def painel_carta(img: str, titulo: str, linhas: list[str], url: str) -> str:
    corpo = "".join(f"<div>{_e(l)}</div>" for l in linhas)
    return (f'<div class="painel"><img src="{_e(img)}" alt="{_e(titulo)}"/><div><div class="t">{_e(titulo)}</div>'
            f'{corpo}<div style="margin-top:8px"><a href="{_e(url)}" target="_blank" rel="noopener">Abrir no TCGplayer</a></div></div></div>')
