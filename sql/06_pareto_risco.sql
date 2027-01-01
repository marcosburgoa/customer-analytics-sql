-- 06_pareto_risco.sql
-- (a) Concentração de receita: quanto da receita vem dos 10% melhores clientes (decis) e curva por percentil.
-- (b) Valor em risco: receita dos segmentos que pararam de comprar.
--     receita_historica  = tudo o que o segmento já comprou
--     receita_anual_24m  = média anual dos últimos 24 meses antes da data de referência (o que se deixa de ganhar por ano)

DROP TABLE IF EXISTS pareto_decis;
CREATE TABLE pareto_decis AS
WITH decis AS (
    SELECT cliente_id, valor, NTILE(10) OVER (ORDER BY valor DESC, cliente_id) AS decil FROM cliente_rfm
)
SELECT
    decil,
    COUNT(*)                                                          AS clientes,
    ROUND(SUM(valor), 2)                                              AS receita,
    ROUND(100.0 * SUM(valor) / SUM(SUM(valor)) OVER (), 1)            AS pct_receita,
    ROUND(100.0 * SUM(SUM(valor)) OVER (ORDER BY decil) / SUM(SUM(valor)) OVER (), 1) AS pct_receita_acumulada
FROM decis
GROUP BY decil
ORDER BY decil;

DROP TABLE IF EXISTS pareto_curva;
CREATE TABLE pareto_curva AS
WITH pct AS (
    SELECT valor, NTILE(100) OVER (ORDER BY valor DESC, cliente_id) AS percentil FROM cliente_rfm
)
SELECT
    percentil,
    ROUND(100.0 * SUM(SUM(valor)) OVER (ORDER BY percentil) / SUM(SUM(valor)) OVER (), 2) AS pct_receita_acumulada
FROM pct
GROUP BY percentil
ORDER BY percentil;

DROP TABLE IF EXISTS pareto_por_segmento;
CREATE TABLE pareto_por_segmento AS
WITH decis AS (
    SELECT cliente_id, NTILE(10) OVER (ORDER BY valor DESC, cliente_id) AS decil FROM cliente_rfm
)
SELECT s.segmento, COUNT(*) AS clientes_top10
FROM decis d JOIN cliente_segmento s USING (cliente_id)
WHERE d.decil = 1
GROUP BY s.segmento;

DROP TABLE IF EXISTS valor_risco;
CREATE TABLE valor_risco AS
WITH recente AS (
    SELECT c.cliente_id, SUM(c.valor_compra) AS receita_24m
    FROM stg_compras c
    WHERE c.data_compra <= (SELECT data_referencia FROM parametros)
      AND c.data_compra >  date((SELECT data_referencia FROM parametros), '-24 months')
    GROUP BY c.cliente_id
)
SELECT
    s.segmento,
    COUNT(*)                                       AS clientes,
    ROUND(SUM(s.valor), 2)                         AS receita_historica,
    ROUND(SUM(COALESCE(r.receita_24m, 0)) / 2, 2) AS receita_anual_24m,
    ROUND(SUM(s.valor) / COUNT(*), 2)              AS receita_historica_por_cliente
FROM cliente_segmento s LEFT JOIN recente r USING (cliente_id)
GROUP BY s.segmento;

-- (c) Quando os clientes de cada segmento compraram pela última vez (por ano).
DROP TABLE IF EXISTS ultima_compra_ano;
CREATE TABLE ultima_compra_ano AS
SELECT s.segmento, CAST(substr(r.ultima_compra, 1, 4) AS INTEGER) AS ano, COUNT(*) AS clientes
FROM cliente_segmento s JOIN cliente_rfm r USING (cliente_id)
GROUP BY s.segmento, ano;
