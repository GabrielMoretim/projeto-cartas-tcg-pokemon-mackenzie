# \# Rastreabilidade

# 

# | # | Pergunta | Tabelas gold | Função | Teste | Painel |

# |---|---|---|---|---|---|

# | 1 | Cartas que mais valorizaram/desvalorizaram (carta × câmbio × cruzado) | `fato\_preco\_diario`, `dim\_produto` | `analytics.pergunta1` | `test\_analytics.py` (decomposição 10%/5%/15,5%, filtro de US$ 1, nulo não vira zero) | Aba 1 |

# | 2 | Selado × cartas Double Rare+ (base 100) | `fato\_preco\_diario`, `dim\_produto` | `pergunta2` | `test\_perguntas.py::test\_pergunta2\_...` (base 100, exclusão de cases; ADR 0009) | Aba 2 |

# | 3 | Coleção da turma que mais valorizou (+ PTAX) | `fato\_preco\_diario`, `dim\_colecao`, `fato\_cambio\_diario` | `pergunta3` | `test\_perguntas.py::test\_pergunta3\_...` (janela comum, Code Card fora) | Aba 3 |

# | 4 | Concentração por raridade e cartas que somam 80% | `fato\_preco\_diario`, `dim\_produto` | `pergunta4` | `test\_perguntas.py::test\_pergunta4\_...` (soma 100%, 7 cartas para 80%) | Aba 4 |

# | 5 | Retorno × volatilidade (> US$ 5) | `fato\_preco\_diario`, `dim\_produto` | `pergunta5` | `test\_perguntas.py::test\_pergunta5\_...` (filtro em dólar, mínimo de 3 dias) | Aba 5 |

# | Desafio | 5 carteiras contra dólar e CDI | `fato\_preco\_diario`, `fato\_cambio\_diario` | `carteira.calcular` | `test\_carteira.py` (unidades inteiras, sem futuro, CDI só em dia útil, preço carregado) | Aba "Desafio" |

# | Câmbio | Última cotação conhecida (09/10 a 13/10/2026) | `fato\_cambio\_diario` | `gold.construir` | `test\_pipeline.py::test\_ptax\_fim\_de\_semana\_e\_feriado\_usam\_a\_sexta` | todas |

# | Coleta | Idempotência e bruto imutável | `raw/` | `collect.coletar` | `test\_collect.py` | — |

# | Placar | Turma com taxas de dólar/CDI diferentes | `gold\_turma/carteira` | `analytics.placar` | `test\_analytics.py::test\_placar\_...` | Aba "Desafio" |

