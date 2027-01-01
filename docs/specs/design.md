# Design: customer-analytics-sql

## 1. Visão geral

```
CSV bruto (Downloads, fora do Git)
   │  python: carrega em lote, remove nome, anonimiza id
   ▼
SQLite  data/varejo.db  (fora do Git)
   │  sql/01 ... sql/07  (executados em ordem)
   ▼
tabelas e views:  raw_compras → stg_compras → cliente_rfm → cliente_segmento → resumo_segmento ...
   │  python: lê só tabelas agregadas
   ▼
reports/data/*.json  →  notebook (gráficos)  →  reports/relatorio.html
```

Regra: **Python não calcula métricas de negócio.** Ele carrega o CSV, executa os arquivos SQL, lê os resultados agregados e desenha.

## 2. Estrutura do repositório

```
sql/
  01_staging.sql          limpeza e colunas derivadas (stg_compras), com contagem por regra
  02_rfm_base.sql         recência, frequência e valor por cliente
  03_rfm_scores.sql       notas 1 a 5 (NTILE) e segmento por regra
  04_resumo_segmentos.sql tamanho, receita, ticket, frequência por segmento
  05_perfil_segmentos.sql classe, canal, categoria, fidelidade, satisfação por segmento
  06_pareto_risco.sql     concentração de receita e valor em risco
  07_validacoes.sql       checagens de consistência (devem retornar 0 linhas com erro)
src/
  carregar_base.py        CSV → SQLite (sem nome; id anônimo)
  executar_sql.py         roda os .sql em ordem e exporta agregados para JSON
  gerar_relatorio.py      monta reports/relatorio.html
notebooks/
  01_analise_rfm.ipynb    executa os SQLs, mostra a consulta, a tabela e o gráfico
tests/
  test_validacoes.py      roda 07_validacoes.sql e os testes de privacidade
reports/                  relatorio.html e data/*.json (agregados)
docs/                     specs e log de qualidade
main.py                   faz tudo de ponta a ponta
```

## 3. Modelo de dados

- `raw_compras`: cópia fiel das colunas do CSV, exceto nome do cliente; `cliente_id` é um código anônimo.
- `stg_compras`: compras limpas (sem duplicatas e sem valor zero; idade zero e satisfação fora de 0 a 10 viram nulo; score limitado a 100) e colunas derivadas (ano, mês, região). Cada regra grava sua contagem em `log_qualidade`.
- `cliente_rfm`: uma linha por cliente com `recencia_dias`, `frequencia`, `valor`, `primeira_compra`, `ultima_compra`.
- `cliente_segmento`: notas `r`, `f`, `v` (1 a 5) e `segmento`.
- `resumo_segmento` e `perfil_segmento`: já agregados; são as únicas tabelas lidas pelo Python para publicar.

## 4. Decisões de desenho

1. **RFM por quintis com `NTILE(5)`.** É simples de explicar e balanceia os grupos. Desempates por `cliente_id` para o resultado ser determinístico.
2. **Segmentos por regra sobre R e F** (o valor entra como desempate e como leitura). Tabela proposta:

| Segmento | Regra (notas de 1 a 5) | Ideia |
|---|---|---|
| Campeões | R ≥ 4 e F ≥ 4 | compram muito e recentemente |
| Fiéis | R ≥ 3 e F ≥ 4 | compram muito, um pouco menos recentes |
| Potenciais | R ≥ 4 e F ≤ 3 | recentes, ainda pouco frequentes |
| Em risco | R ≤ 2 e F ≥ 3 | bons clientes que sumiram |
| Hibernando | R ≤ 2 e F ≤ 2, valor acima da mediana | pouco ativos, com algum valor |
| Perdidos | R = 1 e F ≤ 2 | sem compra há muito tempo e pouco valor |

   As regras cobrem todos os casos; o que sobrar cai em "Outros" e a validação exige que esse grupo seja pequeno. Os limites serão ajustados olhando a distribuição real, e a decisão fica registrada em `docs/specs/decisoes.md`.
3. **Data de referência fixa** (parâmetro em uma tabela `parametros`), nunca `date('now')`, para o resultado não mudar com o tempo.
4. **Sensibilidade:** o notebook repete a segmentação com a data de 30/06/2024 e mostra quantos clientes mudam de segmento, por causa da dúvida sobre os últimos meses de 2024.
5. **Janelas e CTEs** em vez de subconsultas aninhadas; funções de janela usadas onde fazem sentido (`NTILE`, `SUM() OVER` para o Pareto, `LAG` para o intervalo entre compras).
6. **Relatório HTML único e offline**, igual ao estilo do projeto 1: seções Resumo, Segmentos, Risco, Ações, Como foi feito.
7. **Privacidade:** `verificar_privacidade` reaproveitado do projeto 1 (cópia, sem dependência entre repositórios).

## 5. Relatório para executivos

1. **Resumo:** 3 números (clientes, clientes em risco, receita em risco) e a recomendação principal.
2. **Mapa dos segmentos:** tamanho e receita de cada segmento (gráfico de barras lado a lado).
3. **Quem são:** perfil de cada segmento em linguagem simples.
4. **Quanto vale o risco:** receita histórica dos segmentos Em risco e Hibernando.
5. **O que fazer:** tabela segmento × ação × indicador.
6. **Como foi feito e limitações:** uma página, com link para os SQLs.

## 6. Riscos

| Risco | Mitigação |
|---|---|
| Últimos meses de 2024 incompletos distorcem a recência | Análise de sensibilidade com data anterior; limitação explícita |
| 1,8 mi de linhas lento no SQLite | Índices por `cliente_id` e `data_compra`; carga em lotes |
| Segmentos com tamanhos desbalanceados | Revisar regras pela distribuição real; registrar em `decisoes.md` |
| Resultado diferente entre execuções | Data fixa, desempates explícitos, teste de determinismo |
| Vazamento de nome ou de identificador | Nome nunca entra no banco; testes de privacidade |
