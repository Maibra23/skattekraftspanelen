-- Fråga: hur många kommuner tappade i index fast skattekraften i kronor ökade?
-- SQL: LAG(..., 5) för femårsförändringen och FILTER-aggregat.
-- README: 2021 till 2026 ökade skattekraften i kronor i alla 290 kommuner, men 173 sjönk i index.
WITH femar AS (
    SELECT kommun_kod, year,
           vart_index_oviktat  - LAG(vart_index_oviktat, 5)  OVER w AS indexforandring,
           tax_base_per_capita - LAG(tax_base_per_capita, 5) OVER w AS kronforandring,
           drift_5y
    FROM kommun_ar
    WINDOW w AS (PARTITION BY kommun_kod ORDER BY year)
)
SELECT year,
       count(*)                                        AS kommuner,
       count(*) FILTER (WHERE kronforandring > 0)      AS okade_i_kronor,
       count(*) FILTER (WHERE indexforandring < 0)     AS sjonk_i_index,
       max(abs(indexforandring - drift_5y))            AS max_avvikelse_mot_artefakt
FROM femar
WHERE indexforandring IS NOT NULL
GROUP BY year
ORDER BY year;
