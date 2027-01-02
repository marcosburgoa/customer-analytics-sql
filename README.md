# Segmentação de clientes com SQL (RFM)

Análise em **SQL** de **100 mil clientes** e **1,8 milhão de compras** (jan/2018 a dez/2024) de uma rede de varejo, para responder:
**quem são os clientes mais valiosos, quem está em risco de deixar de comprar e o que fazer com cada grupo?**

O público-alvo é um executivo de negócio. Por isso, o resultado é um relatório com ações por grupo de clientes, não um modelo de previsão.
É a continuação do projeto [retail-sales-eda](https://github.com/marcosburgoa/retail-sales-eda): lá se viu que 40% dos clientes de 2022 não voltaram em 2023; aqui se mostra **quais** são e **o que fazer**.

> A empresa é real e seu nome não é citado em nenhum lugar do projeto. A base bruta **não** está no repositório, e todos os resultados publicados são agregados.

## Por onde começar

1. Leia [`docs/RESUMO.md`](docs/RESUMO.md): meia página com a pergunta, o método e o resultado.
2. Abra `reports/relatorio.html` no navegador (não abra no editor de texto).
3. Leia `sql/` na ordem 01 a 08, depois `notebooks/01_analise_rfm.ipynb`. Eles são o caminho de aprendizado: mostram o raciocínio passo a passo.
4. Ficou em dúvida com um termo? Procure em [`docs/GLOSSARIO.md`](docs/GLOSSARIO.md).
5. Só depois, se quiser ver como foi feito por dentro, abra `src/` e `main.py`.

## Entregas

| Entrega | Arquivo |
|---|---|
| Relatório para executivos (HTML, funciona offline) | [`reports/relatorio.html`](reports/relatorio.html) |
| Consultas SQL numeradas e comentadas | [`sql/`](sql) |
| Notebook com cada consulta, resultado e gráfico | [`notebooks/01_analise_rfm.ipynb`](notebooks/01_analise_rfm.ipynb) |
| Especificações e decisões do projeto | [`docs/specs/`](docs/specs) |

## O que a análise encontrou

- **40% dos clientes já pararam de comprar** (grupos Em risco, Hibernando e Perdidos). Eles somam R$ 125,9 milhões de receita histórica, 45% do total, mas hoje compram cerca de R$ 19,5 milhões por ano.
- **Campeões** (17% dos clientes) geram **30% da receita**. Protegê-los é a prioridade.
- **Em risco** (26% dos clientes, R$ 104 milhões de receita histórica) é o grupo de maior potencial de reativação. Cerca de 7 em cada 10 fizeram a última compra em 2022, e quanto mais tempo parado, mais difícil reativar; por isso a campanha deve ter **grupo de controle** para medir o efeito real.
- **Os 10% melhores clientes geram 35% da receita.** Perder poucos clientes do topo custa mais do que perder muitos do fim da fila.
- **Perdidos** rendem só 2% da receita e não justificam ação individual.
- A segmentação é estável nos grandes blocos (68% dos ativos seguem ativos e 81% dos parados seguem parados entre junho e dezembro de 2024), e mais fluida entre segmentos vizinhos.

## Como funciona

```
CSV bruto (fora do Git) → SQLite → sql/01 … 08 → tabelas agregadas → notebook e relatório HTML
```

| Arquivo | O que faz |
|---|---|
| `01_staging.sql` | Limpeza da base, com as regras contadas em `log_qualidade` |
| `02_rfm_base.sql` | Recência, frequência e valor por cliente, em uma data de referência fixa |
| `03_rfm_scores.sql` | Notas de 1 a 5 por quintil (`NTILE`) e sete segmentos |
| `04_resumo_segmentos.sql` | Tamanho, receita, ticket e frequência por segmento |
| `05_perfil_segmentos.sql` | Classe, canal, fidelidade e categoria por segmento (grupos com menos de 30 clientes não aparecem) |
| `06_pareto_risco.sql` | Concentração da receita e valor em risco |
| `07_validacoes.sql` | 11 verificações de consistência (todas devem dar zero) |
| `08_sensibilidade.sql` | O que muda se a data de referência for 30/06/2024 |

O Python só carrega o arquivo, executa os SQLs, lê os resultados agregados e desenha os gráficos.

## Como reproduzir

Requisitos: Python 3.12 ou superior. O SQLite já vem com o Python.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:BASE_CSV = "C:/caminho/para/base_segmentacao_treinamento_v2.csv"
python main.py
```

O `main.py` cria o banco em `data/varejo.db`, roda os SQLs, executa o notebook e gera `reports/relatorio.html` (cerca de 1 minuto e meio).
Sem a base bruta dá para abrir o relatório e rodar os testes (`python -m pytest`); os testes que dependem do banco são ignorados.

## Para fixar

- Cinco lições do projeto: [`docs/APRENDIZADOS.md`](docs/APRENDIZADOS.md).
- Testes para ler como exemplo (os nomes são frases): `tests/test_validacoes.py::test_validacoes_sql_sem_violacoes` e `tests/test_validacoes.py::test_nome_do_cliente_nao_esta_no_banco`.

## Privacidade

- A base bruta, o banco (`data/`, `*.db`, `*.csv`, `*.parquet`) ficam fora do Git.
- O **nome do cliente nunca entra no banco**, e o identificador vira um código anônimo.
- O relatório usa só tabelas agregadas; grupos com menos de 30 clientes não são exibidos.
- `tests/test_validacoes.py` verifica identificadores e, opcionalmente, termos proibidos (variável `TERMOS_PROIBIDOS`) em todos os arquivos publicáveis.
- Regra de rotina nos cinco projetos: dados brutos e arquivos tratados nunca vão para o Git (o `.gitignore` é o mesmo em todos), e só tabelas agregadas, sem grupos pequenos, são publicadas.

## Limitações

- O RFM descreve o comportamento passado; **não é previsão** e não mede causa.
- As notas são por quintis, ou seja, relativas ao conjunto de clientes na data de referência.
- A análise usa receita; não há dados de margem nem de custo de campanha.
- Assumiu-se que `valor_compra` é o total da compra (validado estatisticamente, a confirmar com a empresa).
- Os últimos meses de 2024 podem estar incompletos na base; por isso há a análise de sensibilidade.

## Tecnologias

SQL (SQLite), Python (pandas, Plotly), Jupyter. Relatório em HTML, CSS e JavaScript puro.
