"""Utilitários do projeto customer-analytics-sql: caminhos, privacidade e tema de gráficos."""
from __future__ import annotations

import os
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
MINIMO_CLIENTES = 30
NOME_ARQUIVO_BASE = "base_segmentacao_treinamento_v2.csv"
BANCO = RAIZ / "data" / "varejo.db"
PASTA_SQL = RAIZ / "sql"
DATA_REFERENCIA = "2024-12-31"
DATA_SENSIBILIDADE = "2024-06-30"

PALETA = ["#0072B2", "#E69F00", "#009E73", "#D55E00", "#CC79A7", "#56B4E9", "#F0E442", "#555555"]
COLUNAS_PROIBIDAS = {"nome_cliente", "id_cliente"}


def caminho_base() -> Path:
    """Caminho do CSV bruto: variável BASE_CSV ou data/raw/."""
    valor = os.environ.get("BASE_CSV")
    caminho = Path(valor) if valor else RAIZ / "data" / "raw" / NOME_ARQUIVO_BASE
    if not caminho.exists():
        raise FileNotFoundError(
            f"Base não encontrada em {caminho}. Defina a variável BASE_CSV ou "
            f"coloque o arquivo em data/raw/{NOME_ARQUIVO_BASE}."
        )
    return caminho


def suprimir_grupos_pequenos(df: pd.DataFrame, coluna_clientes: str, minimo: int = MINIMO_CLIENTES) -> pd.DataFrame:
    """Remove linhas agregadas de grupos com menos de `minimo` clientes (privacidade)."""
    return df[df[coluna_clientes] >= minimo].copy()


def _termos_proibidos() -> list[str]:
    bruto = os.environ.get("TERMOS_PROIBIDOS", "")
    return [t.strip().lower() for t in bruto.split(",") if t.strip()]


def verificar_privacidade(objeto) -> None:
    """Falha se houver colunas de identificação (DataFrame) ou termos de TERMOS_PROIBIDOS (texto)."""
    if isinstance(objeto, pd.DataFrame):
        achadas = COLUNAS_PROIBIDAS.intersection(objeto.columns)
        if achadas:
            raise AssertionError(f"Colunas proibidas presentes: {sorted(achadas)}")
        return
    texto = str(objeto).lower()
    for termo in _termos_proibidos():
        if termo in texto:
            raise AssertionError("Termo proibido encontrado no conteúdo (ver TERMOS_PROIBIDOS).")
