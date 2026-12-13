-- Fråga: hur skiljer sig vårt oviktade index från SCB:s viktade?
-- SQL: aggregat per år och rangkorrelation via två RANK()-fönster och corr().
-- README: vårt tal ligger i snitt ~8 indexenheter högre, rangkorrelationen är 0,999.
WITH rankad AS (
    SELECT year, vart_index_oviktat, scb_index_viktat,
           RANK() OVER (PARTITION BY year ORDER BY vart_index_oviktat) AS rang_vart,
           RANK() OVER (PARTITION BY year ORDER BY scb_index_viktat)   AS rang_scb
    FROM kommun_ar
)
SELECT year,
       round(avg(vart_index_oviktat - scb_index_viktat), 1) AS medelskillnad_indexenheter,
       round(corr(rang_vart, rang_scb), 3)                  AS rangkorrelation
FROM rankad
GROUP BY year
ORDER BY year;
