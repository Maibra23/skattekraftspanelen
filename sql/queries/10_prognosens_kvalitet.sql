-- Fråga: hur bra är prognosen, mätt i efterhand?
-- SQL: aggregat över prognostabellen och jämförelse mot naiva alternativ.
SELECT origin_year, horizon, target_year,
       count(*)                                        AS kommuner,
       round(avg(interval_coverage_measured), 3)       AS uppmatt_tackning,
       round(avg(backtest_spearman), 3)                AS rangkorrelation_efterhand,
       round(avg(backtest_rmse), 2)                    AS rmse_modell,
       round(avg(backtest_naive_rmse), 2)              AS rmse_naiv,
       round(avg(backtest_persistence_rmse), 2)        AS rmse_oforandrad
FROM forecast
GROUP BY ALL;
