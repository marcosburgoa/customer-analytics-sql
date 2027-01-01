-- 05_perfil_segmentos.sql
-- Perfil de cada segmento: classe socioeconômica, canal preferido, programa de fidelidade e categoria principal.
-- Privacidade: grupos com menos de 30 clientes não são gravados.
-- Atributos do cliente vêm da compra mais recente (classe, canal e fidelidade podem variar entre compras).

DROP TABLE IF EXISTS cliente_perfil;
CREATE TABLE cliente_perfil AS
WITH ultima AS (
    SELECT
        cliente_id, classe, canal_preferido, fidelidade, satisfacao, score_fidelidade,
        ROW_NUMBER() OVER (PARTITION BY cliente_id ORDER BY data_compra DESC, rowid DESC) AS posicao
    FROM stg_compras
),
categoria AS (
    SELECT
        cliente_id, categoria_produto,
        ROW_NUMBER() OVER (PARTITION BY cliente_id ORDER BY SUM(valor_compra) DESC, categoria_produto) AS posicao
    FROM stg_compras
    GROUP BY cliente_id, categoria_produto
),
sat AS (SELECT cliente_id, AVG(satisfacao) AS satisfacao_media FROM stg_compras GROUP BY cliente_id)
SELECT
    u.cliente_id, u.classe, u.canal_preferido, u.fidelidade, c.categoria_produto AS categoria_principal,
    s.satisfacao_media, u.score_fidelidade
FROM ultima AS u
JOIN categoria AS c ON c.cliente_id = u.cliente_id AND c.posicao = 1
JOIN sat       AS s ON s.cliente_id = u.cliente_id
WHERE u.posicao = 1;

CREATE UNIQUE INDEX ix_perfil_cliente ON cliente_perfil (cliente_id);

DROP TABLE IF EXISTS perfil_segmento;
CREATE TABLE perfil_segmento AS
WITH longo AS (
    SELECT s.segmento, 'Classe socioeconômica' AS dimensao, p.classe AS categoria, s.cliente_id
      FROM cliente_segmento s JOIN cliente_perfil p USING (cliente_id)
    UNION ALL
    SELECT s.segmento, 'Canal preferido', p.canal_preferido, s.cliente_id
      FROM cliente_segmento s JOIN cliente_perfil p USING (cliente_id)
    UNION ALL
    SELECT s.segmento, 'Programa de fidelidade', p.fidelidade, s.cliente_id
      FROM cliente_segmento s JOIN cliente_perfil p USING (cliente_id)
    UNION ALL
    SELECT s.segmento, 'Categoria principal', p.categoria_principal, s.cliente_id
      FROM cliente_segmento s JOIN cliente_perfil p USING (cliente_id)
),
contagem AS (
    SELECT segmento, dimensao, categoria, COUNT(*) AS clientes FROM longo GROUP BY segmento, dimensao, categoria
)
SELECT
    segmento, dimensao, categoria, clientes,
    ROUND(100.0 * clientes / SUM(clientes) OVER (PARTITION BY segmento, dimensao), 1) AS pct_no_segmento
FROM contagem
WHERE clientes >= 30;

DROP TABLE IF EXISTS satisfacao_segmento;
CREATE TABLE satisfacao_segmento AS
SELECT
    s.segmento,
    COUNT(p.satisfacao_media)            AS clientes_com_nota,
    ROUND(AVG(p.satisfacao_media), 2)    AS satisfacao_media,
    ROUND(AVG(p.score_fidelidade), 1)    AS score_fidelidade_medio
FROM cliente_segmento s JOIN cliente_perfil p USING (cliente_id)
GROUP BY s.segmento
HAVING COUNT(p.satisfacao_media) >= 30;
