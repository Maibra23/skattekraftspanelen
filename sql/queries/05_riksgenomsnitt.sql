-- Fråga: hur mycket har genomsnittlig skattekraft vuxit i kronor, och hur mycket av det är prisökningar?
-- SQL: aggregat per år och FIRST_VALUE för tillväxten sedan första året.
-- README: riksgenomsnittet steg från 162 909 kr till 248 378 kr mellan 2010 och 2026, alltså 52 procent.
WITH per_ar AS (
    SELECT year, avg(tax_base_per_capita) AS genomsnitt
    FROM panel
    GROUP BY year
)
SELECT year,
       round(genomsnitt)                                                        AS genomsnitt_kr,
       round(100 * (genomsnitt / FIRST_VALUE(genomsnitt) OVER (ORDER BY year) - 1), 1) AS tillvaxt_sedan_start_pct
FROM per_ar
ORDER BY year;
