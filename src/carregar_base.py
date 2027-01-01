"""Carrega o CSV bruto no SQLite (tabela raw_compras), sem o nome do cliente e com id anônimo."""
from __future__ import annotations

import sqlite3

import pandas as pd

from src.utils import BANCO, caminho_base

LOTE = 200_000


def carregar() -> int:
    csv = caminho_base()
    BANCO.parent.mkdir(parents=True, exist_ok=True)
    if BANCO.exists():
        BANCO.unlink()

    # 1ª leitura: só os ids, para criar um código anônimo estável (ordem alfabética do id original)
    ids = pd.read_csv(csv, usecols=["id_cliente"], dtype=str)["id_cliente"]
    codigos = {original: f"C{i:06d}" for i, original in enumerate(sorted(ids.unique()), start=1)}

    con = sqlite3.connect(BANCO)
    total = 0
    for lote in pd.read_csv(csv, chunksize=LOTE, encoding="utf-8"):
        lote = lote.drop(columns=["nome_cliente"])  # o nome nunca entra no banco
        lote.insert(0, "cliente_id", lote.pop("id_cliente").map(codigos))
        lote.to_sql("raw_compras", con, if_exists="append", index=False)
        total += len(lote)
    con.execute("CREATE INDEX ix_raw_cliente ON raw_compras (cliente_id)")
    con.commit()
    con.close()
    print(f"raw_compras: {total:,} linhas carregadas em {BANCO.name}".replace(",", "."))
    return total


if __name__ == "__main__":
    carregar()
