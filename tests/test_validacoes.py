"""Testes: validações SQL, determinismo da segmentação e privacidade dos arquivos publicáveis.

Os testes que dependem do banco (data/varejo.db) são ignorados se ele não existir;
nesse caso rode `python main.py` antes. Para checar o nome da empresa sem escrevê-lo no repositório:
    $env:TERMOS_PROIBIDOS = "termo1,termo2"
"""
import json
import re
import sqlite3

import pytest

from src.utils import BANCO, RAIZ, _termos_proibidos, suprimir_grupos_pequenos

pytestmark_banco = pytest.mark.skipif(not BANCO.exists(), reason="Banco não criado (rode python main.py)")


@pytestmark_banco
def test_validacoes_sql_sem_violacoes():
    con = sqlite3.connect(BANCO)
    linhas = con.execute("SELECT verificacao, violacoes FROM validacoes").fetchall()
    con.close()
    assert linhas, "Tabela de validações vazia"
    erros = [(v, n) for v, n in linhas if n != 0]
    assert not erros, f"Validações com violações: {erros}"


@pytestmark_banco
def test_segmentacao_deterministica():
    """Rodar 02 e 03 de novo com a mesma data gera exatamente os mesmos segmentos."""
    from src.executar_sql import conectar, rfm
    from src.utils import DATA_REFERENCIA

    con = conectar()
    antes = con.execute("SELECT cliente_id, segmento FROM cliente_segmento ORDER BY cliente_id").fetchall()
    rfm(con, DATA_REFERENCIA)
    depois = con.execute("SELECT cliente_id, segmento FROM cliente_segmento ORDER BY cliente_id").fetchall()
    con.close()
    assert antes == depois


@pytestmark_banco
def test_nome_do_cliente_nao_esta_no_banco():
    con = sqlite3.connect(BANCO)
    colunas = {c[1] for c in con.execute("PRAGMA table_info(raw_compras)")}
    con.close()
    assert "nome_cliente" not in colunas and "id_cliente" not in colunas


def test_suprimir_grupos_pequenos():
    import pandas as pd

    df = pd.DataFrame({"g": ["a", "b"], "clientes": [29, 30]})
    assert list(suprimir_grupos_pequenos(df, "clientes").g) == ["b"]


ARQUIVOS = [a for a in (
    list((RAIZ / "reports").rglob("*.html")) + list((RAIZ / "reports").rglob("*.json"))
    + list((RAIZ / "docs").rglob("*.md")) + list((RAIZ / "notebooks").glob("*.ipynb"))
    + list((RAIZ / "sql").glob("*.sql")) + [RAIZ / "README.md"]
) if a.exists()]


@pytest.mark.parametrize("arquivo", ARQUIVOS, ids=lambda a: str(a.relative_to(RAIZ)))
def test_arquivos_publicaveis(arquivo):
    texto = arquivo.read_text(encoding="utf-8", errors="ignore")
    for termo in _termos_proibidos():
        assert termo not in texto.lower(), f"Termo proibido em {arquivo.name}"
    if arquivo.suffix in {".json", ".html"}:
        assert not re.search(r"\bCLI_\d+\b", texto), "Id original de cliente encontrado"
        assert not re.search(r"\bC\d{6}\b", texto), "Id anônimo de cliente encontrado"


def test_grupos_pequenos_nao_publicados():
    perfil = json.loads((RAIZ / "reports" / "data" / "perfil.json").read_text(encoding="utf-8"))
    assert all(p["clientes"] >= 30 for p in perfil)


def test_dados_nao_versionados():
    gitignore = (RAIZ / ".gitignore").read_text(encoding="utf-8")
    for padrao in ("/data/", "*.csv", "*.parquet", "*.db"):
        assert padrao in gitignore
