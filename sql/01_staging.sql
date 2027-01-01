-- 01_staging.sql
-- Limpa a base bruta e cria stg_compras, a tabela usada por todas as análises.
-- Cada regra de qualidade grava a quantidade de linhas afetadas em log_qualidade.
-- Regras (as mesmas do projeto retail-sales-eda):
--   Q1 duplicatas exatas removidas | Q2 idade 0 vira nulo | Q3 score acima de 100 limitado a 100
--   Q4 satisfação fora de 0 a 10 vira nulo | Q5 compras de valor zero excluídas
--   Q6 "Sem registro" para dispositivo e resposta à campanha (ausência tem significado)

DROP TABLE IF EXISTS log_qualidade;
CREATE TABLE log_qualidade (regra TEXT, coluna TEXT, decisao TEXT, linhas INTEGER);

DROP TABLE IF EXISTS compras_unicas;
CREATE TABLE compras_unicas AS SELECT DISTINCT * FROM raw_compras;

INSERT INTO log_qualidade VALUES
  ('Q0', '(todas)', 'Linhas originais', (SELECT COUNT(*) FROM raw_compras)),
  ('Q1', '(todas)', 'Duplicatas exatas removidas',
      (SELECT COUNT(*) FROM raw_compras) - (SELECT COUNT(*) FROM compras_unicas)),
  ('Q2', 'idade', 'Idade 0 convertida para nulo', (SELECT COUNT(*) FROM compras_unicas WHERE idade = 0)),
  ('Q3', 'score_fidelidade', 'Limitado a 100', (SELECT COUNT(*) FROM compras_unicas WHERE score_fidelidade > 100)),
  ('Q4', 'satisfacao_cliente', 'Fora de 0 a 10 convertida para nulo',
      (SELECT COUNT(*) FROM compras_unicas WHERE satisfacao_cliente < 0 OR satisfacao_cliente > 10)),
  ('Q5', 'valor_compra', 'Compras de valor zero excluídas', (SELECT COUNT(*) FROM compras_unicas WHERE valor_compra <= 0)),
  ('Q6', 'dispositivo_utilizado', 'Nulo vira "Sem registro"',
      (SELECT COUNT(*) FROM compras_unicas WHERE dispositivo_utilizado IS NULL)),
  ('Q6', 'resposta_campanha_marketing', 'Nulo vira "Sem registro"',
      (SELECT COUNT(*) FROM compras_unicas WHERE resposta_campanha_marketing IS NULL));

DROP TABLE IF EXISTS stg_compras;
CREATE TABLE stg_compras AS
SELECT
    cliente_id,
    data_compra,
    CAST(substr(data_compra, 1, 4) AS INTEGER)                          AS ano,
    substr(data_compra, 1, 7)                                           AS ano_mes,
    canal_compra,
    categoria_produto,
    valor_compra,
    n_itens_por_compra                                                  AS n_itens,
    sexo,
    NULLIF(idade, 0)                                                    AS idade,
    renda_mensal,
    classe_socioeconomica                                               AS classe,
    canal_preferido,
    participa_programa_fidelidade                                       AS fidelidade,
    MIN(score_fidelidade, 100)                                          AS score_fidelidade,
    CASE WHEN satisfacao_cliente BETWEEN 0 AND 10 THEN satisfacao_cliente END AS satisfacao,
    COALESCE(dispositivo_utilizado, 'Sem registro')                     AS dispositivo,
    COALESCE(resposta_campanha_marketing, 'Sem registro')               AS resposta_campanha,
    CASE
        WHEN estado IN ('Acre','Amapá','Amazonas','Pará','Rondônia','Roraima','Tocantins') THEN 'Norte'
        WHEN estado IN ('Alagoas','Bahia','Ceará','Maranhão','Paraíba','Pernambuco','Piauí','Rio Grande do Norte','Sergipe') THEN 'Nordeste'
        WHEN estado IN ('Distrito Federal','Goiás','Mato Grosso','Mato Grosso do Sul') THEN 'Centro-Oeste'
        WHEN estado IN ('Espírito Santo','Minas Gerais','Rio de Janeiro','São Paulo') THEN 'Sudeste'
        WHEN estado IN ('Paraná','Rio Grande do Sul','Santa Catarina') THEN 'Sul'
        ELSE 'Sem registro'
    END                                                                 AS regiao
FROM compras_unicas
WHERE valor_compra > 0;

CREATE INDEX ix_stg_cliente ON stg_compras (cliente_id);
CREATE INDEX ix_stg_data    ON stg_compras (data_compra);

INSERT INTO log_qualidade VALUES
  ('Final', '(todas)', 'Linhas em stg_compras', (SELECT COUNT(*) FROM stg_compras));

DROP TABLE compras_unicas;
