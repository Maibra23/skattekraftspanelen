-- Fråga: går vårt index att räkna fram direkt ur skattekraften i kronor?
-- SQL: fönsterfunktionen AVG() OVER (PARTITION BY year).
-- Vårt index = kommunens skattekraft per invånare / genomsnittet av de 290 kommunerna * 100.
SELECT kommun_kod, kommun_name, year,
       tax_base_per_capita,
       100 * tax_base_per_capita / AVG(tax_base_per_capita) OVER (PARTITION BY year) AS index_sql,
       vart_index_oviktat                                                              AS index_publicerat,
       scb_index_viktat
FROM kommun_ar
ORDER BY year, index_sql DESC;
