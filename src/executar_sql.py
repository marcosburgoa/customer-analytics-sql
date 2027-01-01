"""Executa os arquivos SQL em ordem sobre o banco SQLite."""
from __future__ import annotations

import sqlite3

from src.utils import BANCO, DATA_REFERENCIA, PASTA_SQL


def conectar() -> sqlite3.Connection:
    if not BANCO.exists():
        raise FileNotFoundError("Banco não encontrado. Rode src/carregar_base.py primeiro.")
    return sqlite3.connect(BANCO)


def rodar(con: sqlite3.Connection, arquivo: str) -> None:
    con.executescript((PASTA_SQL / arquivo).read_text(encoding="utf-8"))
    con.commit()


def definir_data_referencia(con: sqlite3.Connection, data: str) -> None:
    con.executescript(
        "DROP TABLE IF EXISTS parametros; CREATE TABLE parametros (data_referencia TEXT);"
    )
    con.execute("INSERT INTO parametros VALUES (?)", (data,))
    con.commit()


def rfm(con: sqlite3.Connection, data: str) -> None:
    definir_data_referencia(con, data)
    rodar(con, "02_rfm_base.sql")
    rodar(con, "03_rfm_scores.sql")


def pipeline_completo(con: sqlite3.Connection | None = None) -> None:
    con = con or conectar()
    rodar(con, "01_staging.sql")
    # sensibilidade: mesma regra com data de referência anterior (últimos meses de 2024 podem estar incompletos)
    from src.utils import DATA_SENSIBILIDADE

    rfm(con, DATA_SENSIBILIDADE)
    con.executescript("DROP TABLE IF EXISTS segmento_sensibilidade; "
                      "CREATE TABLE segmento_sensibilidade AS SELECT cliente_id, segmento FROM cliente_segmento;")
    rfm(con, DATA_REFERENCIA)
    for arq in ["04_resumo_segmentos.sql", "05_perfil_segmentos.sql", "06_pareto_risco.sql", "08_sensibilidade.sql", "07_validacoes.sql"]:
        rodar(con, arq)


if __name__ == "__main__":
    pipeline_completo()
    print("SQLs executados.")
