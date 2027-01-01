# Requisitos: customer-analytics-sql

## 1. Contexto e objetivo

Segmentar os clientes de uma rede de varejo pelo comportamento de compra, usando **SQL como ferramenta principal de análise**, e transformar os segmentos em ações de negócio.

- **Pergunta de negócio:** quem são os clientes mais valiosos, quem está em risco de deixar de comprar e o que fazer com cada grupo?
- **Público:** executivo de negócio, com pouca profundidade em dados. Quem avalia o portfólio também deve encontrar SQL legível e bem organizado.
- **Relação com o projeto 1 (`retail-sales-eda`):** usa a mesma base de compras, mas responde outra pergunta (clientes, não vendas). O projeto 1 achou que 40% dos clientes de 2022 não voltaram em 2023; aqui o foco é saber **quais** clientes e **o que fazer com eles**.
- **Empresa real:** o nome nunca aparece em nenhum arquivo, commit ou texto do repositório.

## 2. Escopo

**Dentro:** segmentação RFM (recência, frequência e valor) feita em SQL; perfil de cada segmento; ações recomendadas por segmento; relatório HTML para executivos.

**Fora:** modelos preditivos (não haverá previsão de churn ou de valor futuro; isso é o projeto 5), testes de hipótese (projeto 3) e painel interativo com filtros.

## 3. Dados

- Base: a mesma do projeto 1, `base_segmentacao_treinamento_v2.csv` (1.817.367 linhas, 100 mil clientes, 2018 a 2024). Fica em `Downloads`, **fora do repositório e sem amostra**. O caminho é informado pela variável `BASE_CSV`.
- A limpeza é refeita **em SQL** (camada de *staging*), seguindo as mesmas regras do projeto 1 (duplicatas, idade zero, satisfação e score fora do intervalo, valor zero). Assim o projeto é independente e mostra tratamento de dados em SQL.
- O nome do cliente **não é carregado** no banco. O identificador do cliente vira um código anônimo.

## 4. Requisitos funcionais

| ID | Requisito |
|---|---|
| RF-1 | Carregar o CSV em um banco SQLite local (`data/varejo.db`, fora do Git), sem a coluna de nome do cliente. |
| RF-2 | Criar em SQL uma camada limpa (`stg_compras`) aplicando as regras de qualidade, cada uma documentada e contada (linhas afetadas). |
| RF-3 | Calcular em SQL uma tabela por cliente com recência (dias desde a última compra), frequência (nº de compras) e valor (receita), em uma **data de referência fixa** e documentada. |
| RF-4 | Pontuar R, F e V de 1 a 5 por quintis (`NTILE`) e definir segmentos de negócio por regras claras (por exemplo, Campeões, Fiéis, Potenciais, Em risco, Perdidos). |
| RF-5 | Para cada segmento, calcular tamanho, receita, % da receita, ticket médio, frequência e recência médias. |
| RF-6 | Perfilar cada segmento (classe socioeconômica, canal preferido, categoria principal, adesão ao programa de fidelidade, satisfação). |
| RF-7 | Medir a **concentração de receita** (curva de Pareto) e o **valor em risco**: receita histórica dos clientes em risco. |
| RF-8 | Recomendar uma ação por segmento, com público, objetivo, indicador de sucesso e limitação. |
| RF-9 | Validar a segmentação: a soma dos segmentos fecha com o total de clientes e de receita; cada cliente está em um único segmento. |
| RF-10 | Gerar um relatório HTML único e offline para executivos, e um notebook que executa os SQLs e mostra os gráficos. |

## 5. Requisitos não funcionais

- **RNF-1 Privacidade:** base e banco fora do Git; só resultados agregados são publicados; segmentos ou grupos com menos de 30 clientes não aparecem isolados; nenhuma linha individual é impressa.
- **RNF-2 Reprodutibilidade:** um único comando (`python main.py`) recria o banco, roda os SQLs na ordem e gera os relatórios; o resultado é o mesmo a cada execução.
- **RNF-3 SQL legível:** arquivos numerados em `sql/`, com comentário de cabeçalho (o que faz e por quê), CTEs nomeadas, sem `SELECT *`, formatação consistente.
- **RNF-4 Linguagem:** repositório, comentários, textos e relatórios em português.
- **RNF-5 Linguagem para executivos:** sem jargão; "RFM" é explicado em uma frase; cada achado vem com "o que fazer".
- **RNF-6 Tamanho:** cada arquivo publicado com menos de 25 MB.

## 6. Critérios de aceite

1. `python main.py` roda do início ao fim com a base em `BASE_CSV` e gera o relatório.
2. Os testes de validação (RF-9) passam: soma dos segmentos igual ao total, um segmento por cliente.
3. Há pelo menos 5 segmentos com ação recomendada cada, e o relatório responde "quem está em risco e quanto vale".
4. Busca por colunas de identificação e pelo nome da empresa nos arquivos publicáveis não encontra nada.
5. O README permite a outra pessoa reproduzir o projeto sem ajuda.

## 7. Decisões já tomadas

- Banco: **SQLite** (sem instalação, reproduzível em qualquer máquina).
- Tema: **segmentação RFM**. Coortes, LTV e cesta de compras ficam como evolução futura.
- Papel do Python: **apenas orquestrar e visualizar**; toda a análise está em SQL.
- Entrega: scripts SQL + notebook + relatório HTML (sem painel interativo).

## 8. Perguntas em aberto

- **Data de referência da recência:** o fim da base (30/12/2024) é o padrão, mas os últimos meses de 2024 podem estar incompletos (achado do projeto 1). A spec propõe usar 31/12/2024 e mostrar a sensibilidade com uma data anterior (30/06/2024).
- **Corte de "perdido":** definido por regra de negócio (ex.: sem compra há mais de 12 meses) ou por quintil de recência? Proposta: quintil, com a regra em dias mostrada no relatório.
