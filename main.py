"""Reproduz o projeto inteiro: carrega a base no SQLite, roda os SQLs, executa o notebook e gera o relatório.

Uso (PowerShell):
    $env:BASE_CSV = "C:/caminho/para/base_segmentacao_treinamento_v2.csv"
    python main.py
"""
from __future__ import annotations

import subprocess
import sys

from src import carregar_base, exportar, executar_sql, gerar_relatorio
from src.utils import RAIZ, caminho_base


def executar_notebook() -> None:
    comando = [
        sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute", "--inplace",
        "--ExecutePreprocessor.timeout=1800", "01_analise_rfm.ipynb",
    ]
    if subprocess.run(comando, cwd=RAIZ / "notebooks").returncode != 0:
        sys.exit("Falha ao executar o notebook 01_analise_rfm.ipynb.")


def main() -> None:
    print(f"Base: {caminho_base()}")
    print("\n>> 1/5 Carregando o CSV no SQLite (sem o nome do cliente) ...")
    carregar_base.carregar()
    print("\n>> 2/5 Executando os SQLs ...")
    executar_sql.pipeline_completo()
    print("\n>> 3/5 Exportando tabelas agregadas ...")
    exportar.exportar()
    print("\n>> 4/5 Executando o notebook ...")
    executar_notebook()
    print("\n>> 5/5 Gerando o relatório ...")
    gerar_relatorio.gerar()
    print("\nPronto. Abra reports/relatorio.html no navegador.")


if __name__ == "__main__":
    main()
