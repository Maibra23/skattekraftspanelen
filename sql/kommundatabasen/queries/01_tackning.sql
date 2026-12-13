-- Fråga: för vilka år finns alla tre projekten, och matchar kommunkoderna?
-- SQL: FULL OUTER JOIN och räkning av rader som saknar motpart.
SELECT coalesce(k.year, h.year) AS year,
       count(k.kommun_kod)                                  AS kri,
       count(h.kommun_kod)                                  AS shai,
       count(*) FILTER (WHERE k.kommun_kod IS NULL OR h.kommun_kod IS NULL) AS utan_motpart
FROM kri k
FULL OUTER JOIN shai h USING (kommun_kod, year)
GROUP BY ALL
ORDER BY year;
