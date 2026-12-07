"""Atualiza a seção de resultados do docs/atam.md com os números do gold local.

Uso, depois de `python -m tcg rebuild`:   python scripts/gerar_atam.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tcg import atam, config, gold  # noqa: E402


def main():
    gid = config.group_id()
    con = gold.abrir_gold()
    try:
        fato, cambio = gold.carregar_fato(con), gold.carregar_cambio(con)
    finally:
        con.close()
    a = atam.analisar(fato[fato.group_id == gid], cambio, gid)
    arq = Path("docs/atam.md")
    arq.write_text(atam.substituir_secao(arq.read_text(encoding="utf-8"), atam.markdown(a)), encoding="utf-8")
    print(f"docs/atam.md atualizado com dados de {a['inicio']:%d/%m} a {a['fim']:%d/%m/%Y} ({a['dias']} dias).")


if __name__ == "__main__":
    main()
