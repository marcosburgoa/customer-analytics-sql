# Tarefas: customer-analytics-sql

Cada tarefa termina com um resultado verificável. Ordem de execução de cima para baixo.

## Fase 0: preparação
- [x] **T0.1** Estrutura de pastas, `.gitignore` (`data/`, `*.db`, `*.csv`, `*.parquet`), `requirements.txt`. *Pronto quando:* `git status` não mostra nada de `data/`.
- [x] **T0.2** Copiar `verificar_privacidade` e o tema de gráficos para `src/utils.py`, com testes. *Pronto quando:* `pytest` passa.

## Fase 1: carga e limpeza
- [x] **T1.1** `src/carregar_base.py`: CSV → `raw_compras` em lotes, sem nome, com id anônimo, e índices. *Pronto quando:* a contagem de linhas bate com o CSV (1.817.367).
- [x] **T1.2** `sql/01_staging.sql`: regras de limpeza e `log_qualidade`. *Pronto quando:* 1.811.005 linhas e R$ 282,2 mi, iguais ao projeto 1.

## Fase 2: RFM
- [x] **T2.1** `sql/02_rfm_base.sql` e tabela `parametros` (data de referência). *Pronto quando:* 100.000 clientes, sem nulos em R, F e V.
- [x] **T2.2** `sql/03_rfm_scores.sql`: quintis e segmentos. *Pronto quando:* cada cliente tem um segmento e o grupo "Outros" tem menos de 2%.
- [x] **T2.3** Ajustar as regras pela distribuição real e registrar em `docs/specs/decisoes.md`.

## Fase 3: análises
- [x] **T3.1** `sql/04_resumo_segmentos.sql`. *Pronto quando:* soma de receita dos segmentos igual ao total.
- [x] **T3.2** `sql/05_perfil_segmentos.sql` com supressão de grupos abaixo de 30 clientes.
- [x] **T3.3** `sql/06_pareto_risco.sql`: concentração e valor em risco.
- [x] **T3.4** Sensibilidade à data de referência (30/06/2024 contra 31/12/2024).
- [x] **T3.5** `sql/07_validacoes.sql` e `tests/test_validacoes.py`.

## Fase 4: relatório
- [x] **T4.1** `src/executar_sql.py`: roda os SQLs em ordem e exporta agregados para `reports/data/`.
- [x] **T4.2** Notebook `01_analise_rfm.ipynb` com cada consulta visível, tabela e gráfico, executado.
- [x] **T4.3** `src/gerar_relatorio.py` e `reports/relatorio.html`. Conferir no navegador (desktop e celular).
- [x] **T4.4** Ações por segmento (RF-8), com indicador de sucesso e limitação.

## Fase 5: fechamento
- [x] **T5.1** `main.py` de ponta a ponta e teste de privacidade dos arquivos publicáveis.
- [x] **T5.2** README em português (objetivo, contexto sem nome da empresa, como reproduzir, resultados, limitações).
- [ ] **T5.3** Confirmar critérios de aceite; commit e PR (publicação via Chrome, com confirmação do usuário).

## Decisões em aberto
- Data de referência da recência e corte de "Perdidos" (ver `requirements.md`, seção 8).
- Confirmar com o usuário a permissão para publicar os resultados agregados antes de T5.3.
