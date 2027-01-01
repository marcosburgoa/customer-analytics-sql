-- 02_rfm_base.sql
-- Uma linha por cliente com Recência, Frequência e Valor.
--   recencia_dias = dias entre a última compra e a data de referência
--   frequencia    = número de compras
--   valor         = receita total do cliente
-- Só entram compras até a data de referência (o que se sabia naquele dia).
-- A data fica na tabela `parametros`, nunca em date('now'), para o resultado não mudar com o tempo.
-- Antes de rodar, o Python grava a data em `parametros` (padrão 2024-12-31).

DROP TABLE IF EXISTS cliente_rfm;
CREATE TABLE cliente_rfm AS
WITH ref AS (SELECT data_referencia FROM parametros)
SELECT
    c.cliente_id,
    CAST(julianday((SELECT data_referencia FROM ref)) - julianday(MAX(c.data_compra)) AS INTEGER) AS recencia_dias,
    COUNT(*)                        AS frequencia,
    ROUND(SUM(c.valor_compra), 2)   AS valor,
    MIN(c.data_compra)              AS primeira_compra,
    MAX(c.data_compra)              AS ultima_compra
FROM stg_compras AS c
WHERE c.data_compra <= (SELECT data_referencia FROM ref)
GROUP BY c.cliente_id;

CREATE UNIQUE INDEX ix_rfm_cliente ON cliente_rfm (cliente_id);
