-- Fråga: vilka variabler går att skilja från slumpen?
-- SQL: CASE på konfidensintervallet.
-- README: omsluter intervallet noll redovisas variabeln som kontroll i stället för drivkraft.
SELECT spec, variable,
       round(coefficient, 3) AS koefficient,
       round(lower_ci, 3)    AS nedre,
       round(upper_ci, 3)    AS ovre,
       CASE WHEN lower_ci > 0 OR upper_ci < 0 THEN 'drivkraft' ELSE 'kontroll' END AS tolkning,
       role                  AS roll_i_appen
FROM coefficients
ORDER BY spec, tolkning, abs(coefficient) DESC;
