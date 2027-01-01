"""Exporta as tabelas agregadas do SQLite para reports/data/*.json (únicos dados que vão ao relatório)."""
from __future__ import annotations

import json
import sqlite3

import pandas as pd

from src.utils import BANCO, DATA_REFERENCIA, DATA_SENSIBILIDADE, RAIZ, suprimir_grupos_pequenos, verificar_privacidade

SAIDA = RAIZ / "reports" / "data"

TABELAS = {
    "resumo": "SELECT * FROM resumo_segmento ORDER BY ordem",
    "perfil": "SELECT * FROM perfil_segmento",
    "satisfacao": "SELECT * FROM satisfacao_segmento",
    "pareto_decis": "SELECT * FROM pareto_decis",
    "pareto_curva": "SELECT * FROM pareto_curva",
    "pareto_top10": "SELECT * FROM pareto_por_segmento",
    "valor_risco": "SELECT * FROM valor_risco",
    "ultima_compra_ano": "SELECT * FROM ultima_compra_ano",
    "sensibilidade_matriz": "SELECT * FROM sensibilidade_matriz",
    "sensibilidade_grupos": "SELECT * FROM sensibilidade_grupos",
    "sensibilidade_resumo": "SELECT * FROM sensibilidade_resumo",
    "qualidade": "SELECT * FROM log_qualidade",
    "validacoes": "SELECT * FROM validacoes",
}


def exportar() -> dict[str, pd.DataFrame]:
    SAIDA.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(BANCO)
    dados = {}
    for nome, consulta in TABELAS.items():
        df = pd.read_sql_query(consulta, con)
        verificar_privacidade(df)
        if nome in {"perfil", "resumo", "valor_risco"}:
            df = suprimir_grupos_pequenos(df, "clientes")
        dados[nome] = df
        (SAIDA / f"{nome}.json").write_text(
            df.to_json(orient="records", force_ascii=False, indent=0), encoding="utf-8"
        )
    meta = {
        "data_referencia": DATA_REFERENCIA,
        "data_sensibilidade": DATA_SENSIBILIDADE,
        "clientes": int(dados["resumo"]["clientes"].sum()),
        "receita": float(dados["resumo"]["receita"].sum()),
        "compras": int(dados["resumo"]["compras"].sum()),
    }
    (SAIDA / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    con.close()
    return dados


if __name__ == "__main__":
    exportar()
    print(f"Tabelas exportadas para {SAIDA}")
