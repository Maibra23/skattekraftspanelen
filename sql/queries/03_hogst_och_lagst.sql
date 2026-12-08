-- Fråga: vilka kommuner har högst och lägst skattekraft senaste året?
-- SQL: två ROW_NUMBER()-fönster och QUALIFY.
-- README (2026): Danderyd 517 000 kr per invånare (index 208), Högsby 198 000 kr (index 80).
SELECT kommun_name, lan_name,
       round(tax_base_per_capita, -3)  AS kronor_per_invanare,
       round(vart_index_oviktat)       AS index
FROM kommun_ar
WHERE year = (SELECT max(year) FROM panel)
QUALIFY ROW_NUMBER() OVER (ORDER BY vart_index_oviktat DESC) <= 5
     OR ROW_NUMBER() OVER (ORDER BY vart_index_oviktat ASC)  <= 5
ORDER BY index DESC;
