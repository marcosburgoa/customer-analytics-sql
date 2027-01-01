-- 07_validacoes.sql
-- Verificações de consistência. Cada linha é uma checagem; `violacoes` deve ser 0.

DROP TABLE IF EXISTS validacoes;
CREATE TABLE validacoes (verificacao TEXT, violacoes INTEGER);

INSERT INTO validacoes VALUES
 ('stg: compras com valor <= 0',
    (SELECT COUNT(*) FROM stg_compras WHERE valor_compra <= 0)),
 ('stg: duplicatas exatas restantes',
    (SELECT COUNT(*) FROM stg_compras) - (SELECT COUNT(*) FROM (SELECT DISTINCT * FROM stg_compras))),
 ('stg: idade 0, score > 100 ou satisfação fora de 0 a 10',
    (SELECT COUNT(*) FROM stg_compras WHERE idade = 0 OR score_fidelidade > 100 OR satisfacao NOT BETWEEN 0 AND 10)),
 ('rfm: clientes com compra até a data de referência sem segmento',
    (SELECT COUNT(DISTINCT cliente_id) FROM stg_compras WHERE data_compra <= (SELECT data_referencia FROM parametros))
     - (SELECT COUNT(*) FROM cliente_segmento)),
 ('rfm: clientes em mais de um segmento',
    (SELECT COUNT(*) FROM (SELECT cliente_id FROM cliente_segmento GROUP BY cliente_id HAVING COUNT(DISTINCT segmento) > 1))),
 ('rfm: notas fora de 1 a 5',
    (SELECT COUNT(*) FROM cliente_segmento WHERE r NOT BETWEEN 1 AND 5 OR f NOT BETWEEN 1 AND 5 OR v NOT BETWEEN 1 AND 5)),
 ('rfm: recência negativa ou frequência menor que 1',
    (SELECT COUNT(*) FROM cliente_rfm WHERE recencia_dias < 0 OR frequencia < 1)),
 ('resumo: soma de clientes difere do total',
    (SELECT ABS(SUM(clientes) - (SELECT COUNT(*) FROM cliente_rfm)) FROM resumo_segmento)),
 ('resumo: soma de receita difere do total (centavos)',
    (SELECT CAST(ABS(ROUND(SUM(receita) - (SELECT SUM(valor) FROM cliente_rfm), 0)) AS INTEGER) FROM resumo_segmento)),
 ('pareto: decis não somam 100% da receita',
    (SELECT CAST(ABS(ROUND(SUM(pct_receita) - 100, 0)) AS INTEGER) FROM pareto_decis)),
 ('perfil: grupos com menos de 30 clientes publicados',
    (SELECT COUNT(*) FROM perfil_segmento WHERE clientes < 30));
