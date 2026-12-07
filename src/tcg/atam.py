"""Resultado do desafio e sensibilidade à taxa de venda (insumo do ATAM)."""
from __future__ import annotations

import pandas as pd

from . import carteira, config

NOMES = {"selado": "Booster box", "cesta_raras": "Cesta de raras", "propria": "Carteira própria",
         "dolar": "Dólar parado", "cdi": "CDI"}
ATIVOS = ("selado", "cesta_raras", "propria")
INICIO, FIM = "<!-- resultados:inicio -->", "<!-- resultados:fim -->"


def _pct(v: float, sinal: bool = True) -> str:
    txt = f"{v * 100:+.2f}%" if sinal else f"{v * 100:.2f}%"
    return txt.replace(".", ",").replace("-", "−")


def _pp(v: float) -> str:
    return (f"{v * 100:+.2f}".replace(".", ",") + " p.p.").replace("-", "−")


def analisar(fato: pd.DataFrame, cambio: pd.DataFrame, group_id: int, taxa: float = config.TAXA_VENDA) -> dict:
    """Calcula as carteiras da coleção com e sem taxa de venda."""
    out, comp = carteira.calcular(fato, cambio, group_id, taxa_venda=taxa)
    datas = pd.to_datetime(out["data"])
    return {"taxa": taxa, "inicio": datas.min(), "fim": datas.max(), "dias": int(datas.nunique()),
            "com": carteira.metricas(out, taxa).set_index("carteira"),
            "sem": carteira.metricas(out, 0.0).set_index("carteira"), "comp": comp}


def markdown(a: dict) -> str:
    """Tabela e frases calculadas: cada afirmação sai dos números, então continua verdadeira quando eles mudam."""
    com, sem, taxa, comp = a["com"], a["sem"], a["taxa"], a["comp"]
    linhas = [
        f"Dados até {a['fim']:%d/%m/%Y} ({a['dias']} dias de série, desde {a['inicio']:%d/%m/%Y}). "
        f"Taxa de venda testada: {taxa:.0%}.", "",
        f"| Carteira | Retorno com taxa de {taxa:.0%} | Retorno sem taxa | Efeito da taxa | "
        "Perda máxima (com taxa) | Excesso sobre o CDI (com taxa) |",
        "|---|---|---|---|---|---|"]
    for k in carteira.CARTEIRAS:
        c, s = com.loc[k], sem.loc[k]
        linhas.append(f"| {NOMES[k]} | {_pct(c.retorno_acumulado)} | {_pct(s.retorno_acumulado)} | "
                      f"{_pp(s.retorno_acumulado - c.retorno_acumulado)} | {_pct(c.perda_maxima, sinal=False)} | "
                      f"{_pp(c.excesso_sobre_cdi)} |")
    linhas.append("")

    melhor_c, melhor_s = com.retorno_acumulado.idxmax(), sem.retorno_acumulado.idxmax()
    linhas.append(f"- Com taxa de {taxa:.0%}, a carteira de maior retorno foi **{NOMES[melhor_c]}** "
                  f"({_pct(com.loc[melhor_c, 'retorno_acumulado'])}); sem taxa, foi **{NOMES[melhor_s]}** "
                  f"({_pct(sem.loc[melhor_s, 'retorno_acumulado'])}). A conclusão "
                  + ("**não muda**" if melhor_c == melhor_s else "**muda**") + " quando a taxa é retirada.")
    cdi_c = [k for k in ATIVOS if com.loc[k, "excesso_sobre_cdi"] > 1e-9]
    cdi_s = [k for k in ATIVOS if sem.loc[k, "excesso_sobre_cdi"] > 1e-9]
    dol_c = [k for k in ATIVOS if com.loc[k, "retorno_acumulado"] > com.loc["dolar", "retorno_acumulado"] + 1e-9]
    dol_s = [k for k in ATIVOS if sem.loc[k, "retorno_acumulado"] > sem.loc["dolar", "retorno_acumulado"] + 1e-9]
    linhas.append(f"- Das 3 carteiras de ativos, superaram o CDI {len(cdi_c)} com taxa e {len(cdi_s)} sem taxa; "
                  f"superaram o dólar parado {len(dol_c)} com taxa e {len(dol_s)} sem taxa.")
    caixa = [f"{NOMES[k]} {comp[k]['caixa_inicial'] / config.CAPITAL:.0%}" for k in ATIVOS if k in comp]
    linhas.append("- Parte do capital que ficou em caixa no dia 1, rendendo CDI: " + "; ".join(caixa) + ".")
    nao = comp.get("cesta_raras", {}).get("cartas_nao_compradas")
    if nao is not None:
        linhas.append(f"- A cesta de raras não comprou {len(nao)} das 10 cartas de maior preço, porque a unidade "
                      "inteira custa mais que os R$ 100 reservados para cada uma (ADR 0003).")
    return "\n".join(linhas)


def substituir_secao(documento: str, novo: str) -> str:
    """Troca o conteúdo entre os marcadores de resultados do ATAM, sem tocar no resto do documento."""
    if INICIO not in documento or FIM not in documento:
        raise ValueError("marcadores de resultados não encontrados em docs/atam.md")
    i, j = documento.index(INICIO) + len(INICIO), documento.index(FIM)
    if j < i:
        raise ValueError("marcadores de resultados fora de ordem em docs/atam.md")
    return documento[:i] + "\n" + novo.strip("\n") + "\n" + documento[j:]
