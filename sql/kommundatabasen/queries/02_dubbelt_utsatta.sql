-- Fråga: vilka kommuner är både ekonomiskt sårbara och har dyra bostäder i förhållande till inkomsten?
-- SQL: join av tre projekt via vyn kommunprofil, villkor på båda klasserna.
SELECT kommun_name, lan_name,
       kri_rank,
       round(boendekostnad_pct_av_inkomst, 1) AS boende_pct_av_inkomst,
       round(skattekraftsindex)               AS skattekraftsindex
FROM kommunprofil
WHERE year = 2024
  AND kri_klass  = 'Hög'
  AND shai_klass = 'Hög'
ORDER BY kri_rank;
