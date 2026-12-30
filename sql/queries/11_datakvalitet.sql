-- Fråga: är panelen komplett, och vilka år saknar förklaringsvariabler?
-- SQL: FILTER-aggregat per år. Saknade värden för 2025 till 2027 är väntade:
-- SCB har ännu inte publicerat arbetslöshet och utbildning för de åren.
SELECT year,
       count(*)                                           AS rader,
       count(*) - count(DISTINCT kommun_kod)              AS dubbletter,
       count(*) FILTER (WHERE tax_base_per_capita IS NULL) AS saknar_skattekraft,
       count(*) FILTER (WHERE unemployment_rate IS NULL)   AS saknar_arbetsloshet,
       count(*) FILTER (WHERE edu_share IS NULL)           AS saknar_utbildning
FROM panel
GROUP BY year
ORDER BY year;
