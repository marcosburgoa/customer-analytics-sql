-- 04_resumo_segmentos.sql
-- Tamanho e valor de cada segmento: clientes, receita, ticket médio, frequência e recência médias.
-- `ordem` define a ordem de apresentação (do mais ao menos saudável).

DROP TABLE IF EXISTS resumo_segmento;
CREATE TABLE resumo_segmento AS
WITH base AS (
    SELECT
        segmento,
        COUNT(*)                   AS clientes,
        SUM(valor)                 AS receita,
        SUM(frequencia)            AS compras,
        AVG(frequencia)            AS frequencia_media,
        AVG(recencia_dias)         AS recencia_media_dias,
        AVG(valor)                 AS receita_por_cliente
    FROM cliente_segmento
    GROUP BY segmento
),
total AS (SELECT SUM(clientes) AS clientes, SUM(receita) AS receita FROM base)
SELECT
    CASE b.segmento
        WHEN 'Campeões' THEN 1 WHEN 'Fiéis' THEN 2 WHEN 'Potenciais' THEN 3
        WHEN 'Precisam de atenção' THEN 4 WHEN 'Em risco' THEN 5
        WHEN 'Hibernando' THEN 6 ELSE 7
    END                                                   AS ordem,
    b.segmento,
    b.clientes,
    ROUND(100.0 * b.clientes / t.clientes, 1)             AS pct_clientes,
    ROUND(b.receita, 2)                                   AS receita,
    ROUND(100.0 * b.receita / t.receita, 1)               AS pct_receita,
    b.compras,
    ROUND(b.receita / b.compras, 2)                       AS ticket_medio,
    ROUND(b.receita_por_cliente, 2)                       AS receita_por_cliente,
    ROUND(b.frequencia_media, 1)                          AS frequencia_media,
    ROUND(b.recencia_media_dias, 0)                       AS recencia_media_dias
FROM base AS b CROSS JOIN total AS t
ORDER BY ordem;
