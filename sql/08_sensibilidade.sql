-- 08_sensibilidade.sql
-- Quanto a segmentação muda se a data de referência for 30/06/2024 em vez de 31/12/2024?
-- Os últimos meses de 2024 podem estar incompletos na base; se muitos clientes mudarem de segmento,
-- a conclusão depende desses meses. Compara só clientes que já existiam em 30/06/2024.

DROP TABLE IF EXISTS sensibilidade_matriz;
CREATE TABLE sensibilidade_matriz AS
SELECT
    a.segmento AS segmento_jun,
    b.segmento AS segmento_dez,
    COUNT(*)   AS clientes
FROM segmento_sensibilidade AS a
JOIN cliente_segmento       AS b USING (cliente_id)
GROUP BY a.segmento, b.segmento;

DROP TABLE IF EXISTS sensibilidade_resumo;
CREATE TABLE sensibilidade_resumo AS
SELECT
    SUM(clientes)                                                                  AS clientes_comparados,
    SUM(CASE WHEN segmento_jun = segmento_dez THEN clientes ELSE 0 END)            AS permaneceram,
    ROUND(100.0 * SUM(CASE WHEN segmento_jun = segmento_dez THEN clientes ELSE 0 END) / SUM(clientes), 1) AS pct_permaneceram
FROM sensibilidade_matriz;

-- Versão simplificada em três grupos: as notas são por quintil (relativas), então a fronteira entre
-- segmentos vizinhos se move com a data. A pergunta de negócio é: quem estava ativo continua ativo?
DROP TABLE IF EXISTS sensibilidade_grupos;
CREATE TABLE sensibilidade_grupos AS
WITH grupos AS (
    SELECT
        CASE WHEN segmento IN ('Campeões','Fiéis','Potenciais') THEN '1 Ativos'
             WHEN segmento = 'Precisam de atenção'              THEN '2 Atenção'
             ELSE '3 Parados' END AS grupo_jun,
        CASE WHEN segmento_dez IN ('Campeões','Fiéis','Potenciais') THEN '1 Ativos'
             WHEN segmento_dez = 'Precisam de atenção'              THEN '2 Atenção'
             ELSE '3 Parados' END AS grupo_dez,
        clientes
    FROM (SELECT segmento_jun AS segmento, segmento_dez, clientes FROM sensibilidade_matriz)
)
SELECT grupo_jun, grupo_dez, SUM(clientes) AS clientes FROM grupos GROUP BY grupo_jun, grupo_dez;
