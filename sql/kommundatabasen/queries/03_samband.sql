-- Fråga: hur hänger finansiell risk, boendekostnad och skattekraft ihop mellan kommuner?
-- SQL: corr() över par av kolumner, ett år i taget.
SELECT year,
       round(corr(kri_score, boendekostnad_pct_av_inkomst), 2) AS risk_mot_boende,
       round(corr(kri_score, skattekraftsindex), 2)            AS risk_mot_skattekraft,
       round(corr(boendekostnad_pct_av_inkomst, skattekraftsindex), 2) AS boende_mot_skattekraft
FROM kommunprofil
GROUP BY year
ORDER BY year;
