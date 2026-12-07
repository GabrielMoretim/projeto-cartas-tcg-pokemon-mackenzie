import pytest

from helpers import cambio_df, fato_df
from tcg import atam


def _analise():
    return atam.analisar(fato_df(1), cambio_df(), 1)


def test_sem_taxa_nunca_rende_menos_e_dolar_cdi_nao_pagam_taxa():
    a = _analise()
    assert set(a["com"].index) == {"selado", "cesta_raras", "propria", "dolar", "cdi"}
    for k in ("selado", "cesta_raras", "propria"):
        assert a["sem"].loc[k, "retorno_acumulado"] >= a["com"].loc[k, "retorno_acumulado"]
    for k in ("dolar", "cdi"):
        assert a["sem"].loc[k, "retorno_acumulado"] == a["com"].loc[k, "retorno_acumulado"]


def test_markdown_traz_tabela_e_frases_calculadas():
    md = atam.markdown(_analise())
    assert md.count("\n| ") >= 5 and "Retorno sem taxa" in md and "Cesta de raras" in md
    assert "Parte do capital que ficou em caixa" in md and "superaram o CDI" in md
    assert "p.p." in md and "p,p" not in md


def test_substituir_secao_preserva_o_resto_e_exige_marcadores():
    doc = f"antes\n{atam.INICIO}\nvelho\n{atam.FIM}\ndepois\n"
    novo = atam.substituir_secao(doc, "NOVO")
    assert "NOVO" in novo and "velho" not in novo and novo.startswith("antes") and novo.endswith("depois\n")
    assert atam.substituir_secao(novo, "NOVO") == novo  # repetir não muda nada
    with pytest.raises(ValueError):
        atam.substituir_secao("sem marcadores", "x")
