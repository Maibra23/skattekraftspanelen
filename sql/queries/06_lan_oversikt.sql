-- Fråga: hur fördelar sig skattekraften över länen?
-- SQL: GROUP BY ROLLUP för en totalrad, median och spridning.
SELECT coalesce(lan_name, 'Riket')               AS lan,
       count(*)                                  AS kommuner,
       round(median(vart_index_oviktat))         AS medianindex,
       round(min(vart_index_oviktat))            AS lagsta,
       round(max(vart_index_oviktat))            AS hogsta,
       count(*) FILTER (WHERE drift_5y < 0)      AS tappade_5_ar
FROM kommun_ar
WHERE year = (SELECT max(year) FROM panel)
GROUP BY ROLLUP (lan_name)
ORDER BY lan_name NULLS LAST;
