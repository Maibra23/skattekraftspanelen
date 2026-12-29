-- Fråga: vilka fem kommuner ligger närmast en vald kommun i index?
-- SQL: självjoin, ABS på avståndet och ROW_NUMBER() per vald kommun.
-- Samma urval som första sidan, Din kommun, gör i Python. Byt namnet för en annan kommun.
WITH senaste AS (
    SELECT * FROM kommun_ar WHERE year = (SELECT max(year) FROM panel)
)
SELECT v.kommun_name AS vald_kommun,
       j.kommun_name AS jamforbar_kommun,
       j.lan_name,
       round(j.vart_index_oviktat, 1)                          AS index,
       round(abs(j.vart_index_oviktat - v.vart_index_oviktat), 2) AS avstand
FROM senaste v
JOIN senaste j ON j.kommun_kod <> v.kommun_kod
WHERE v.kommun_name = 'Eskilstuna'
QUALIFY ROW_NUMBER() OVER (PARTITION BY v.kommun_kod
                           ORDER BY abs(j.vart_index_oviktat - v.vart_index_oviktat)) <= 5
ORDER BY avstand;
