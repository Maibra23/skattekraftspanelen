-- Fråga: hur stor del av avståndet till genomsnittet förklarar utbildning och arbetslöshet?
-- SQL: aritmetik över kolumner, CASE för den största drivkraften.
SELECT kommun_name,
       round(total_gap, 1)                     AS avstand_till_snittet,
       round(contrib_edu_share, 1)             AS utbildning,
       round(contrib_unemployment_rate, 1)     AS arbetsloshet,
       round(residual, 1)                      AS oforklarat,
       CASE
           WHEN abs(contrib_edu_share) >= greatest(abs(contrib_unemployment_rate), abs(residual)) THEN 'utbildning'
           WHEN abs(contrib_unemployment_rate) >= abs(residual)                                 THEN 'arbetslöshet'
           ELSE 'oförklarat'
       END                                     AS storsta_delen
FROM decomposition
ORDER BY abs(total_gap) DESC
LIMIT 20;
