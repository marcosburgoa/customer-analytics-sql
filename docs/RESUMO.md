# Resumo: customer-analytics-sql

**Pergunta.** Quem são os clientes mais valiosos, quem está em risco de parar de comprar e o que fazer com cada grupo?

**Dados.** A mesma base de varejo do `retail-sales-eda` (100 mil clientes, 1,8 milhão de compras), guardada em SQLite. Só resultados agregados são publicados.

**Método, em três linhas.**
1. Limpar e organizar os dados em SQL (`sql/01` a `08`).
2. Dar a cada cliente notas de Recência, Frequência e Valor (RFM) e agrupar em sete segmentos.
3. Medir tamanho, receita e perfil de cada segmento, e conferir a estabilidade.

**Resultado.**
- 40% dos clientes já pararam de comprar (Em risco, Hibernando e Perdidos).
- Os Campeões (17% dos clientes) geram 30% da receita.
- "Em risco" é o grupo de maior potencial de reativação; a campanha deve ter grupo de controle.

**Limites.** A segmentação descreve o passado e não prevê comportamento; depende da data de referência (há um teste de sensibilidade).

**O que você aprende aqui.** SQL de verdade: `NTILE`, agregações, validações que devem dar zero. O Python só desenha.

**Leia primeiro:** `reports/relatorio.html`, depois `sql/` em ordem e o notebook.
