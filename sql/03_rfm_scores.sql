-- 03_rfm_scores.sql
-- Notas de 1 a 5 por quintil (NTILE) e segmento de negócio por regra.
-- Nota 5 = melhor: mais recente, mais frequente, mais valor. Empates são desfeitos por cliente_id
-- para o resultado ser o mesmo a cada execução.
--
-- Segmentos (regras sobre as notas R e F; V ajuda a separar quem está parado):
--   Campeões               R >= 4 e F >= 4
--   Potenciais             R >= 4 e F <= 3
--   Fiéis                  R  = 3 e F >= 4
--   Precisam de atenção    R  = 3 e F <= 3
--   Em risco               R <= 2 e F >= 3
--   Hibernando             R <= 2 e F <= 2 e V >= 3
--   Perdidos               R <= 2 e F <= 2 e V <= 2
-- As regras cobrem todas as combinações: não sobra grupo "Outros".

DROP TABLE IF EXISTS cliente_segmento;
CREATE TABLE cliente_segmento AS
WITH notas AS (
    SELECT
        cliente_id, recencia_dias, frequencia, valor,
        NTILE(5) OVER (ORDER BY recencia_dias DESC, cliente_id) AS r,
        NTILE(5) OVER (ORDER BY frequencia,         cliente_id) AS f,
        NTILE(5) OVER (ORDER BY valor,              cliente_id) AS v
    FROM cliente_rfm
)
SELECT
    cliente_id, recencia_dias, frequencia, valor, r, f, v,
    CASE
        WHEN r >= 4 AND f >= 4 THEN 'Campeões'
        WHEN r >= 4 AND f <= 3 THEN 'Potenciais'
        WHEN r  = 3 AND f >= 4 THEN 'Fiéis'
        WHEN r  = 3 AND f <= 3 THEN 'Precisam de atenção'
        WHEN r <= 2 AND f >= 3 THEN 'Em risco'
        WHEN r <= 2 AND f <= 2 AND v >= 3 THEN 'Hibernando'
        ELSE 'Perdidos'
    END AS segmento
FROM notas;

CREATE UNIQUE INDEX ix_seg_cliente ON cliente_segmento (cliente_id);
