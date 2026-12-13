-- Databasschema för Skattekraftspanelen i DuckDB.
-- Kör från repots rot:  duckdb data/skattekraft.duckdb < sql/schema.sql
-- eller:                python sql/build_database.py
-- Parquetfilerna i data/processed och artifacts är den enda källan till sanning.
-- Databasen är en kopia som kan byggas om, därför ignoreras den av git.

-- Panelen: en rad per kommun och år, 2010 till 2026.
CREATE OR REPLACE TABLE panel AS
SELECT * FROM read_parquet('data/processed/panel.parquet');

-- Vårt oviktade index och förflyttningen över 1, 3, 5 och 10 år.
CREATE OR REPLACE TABLE position AS
SELECT * FROM read_parquet('artifacts/position.parquet');

-- Modellresultat.
CREATE OR REPLACE TABLE coefficients       AS SELECT * FROM read_parquet('artifacts/coefficients.parquet');
CREATE OR REPLACE TABLE coefficients_cross AS SELECT * FROM read_parquet('artifacts/coefficients_cross.parquet');
CREATE OR REPLACE TABLE decomposition      AS SELECT * FROM read_parquet('artifacts/decomposition_cross.parquet');
CREATE OR REPLACE TABLE forecast           AS SELECT * FROM read_parquet('artifacts/forecast.parquet');

-- Uppslagstabeller, så att namn bara lagras en gång.
CREATE OR REPLACE TABLE kommun AS
SELECT DISTINCT kommun_kod, kommun_name, lan_kod FROM panel;

CREATE OR REPLACE TABLE lan AS
SELECT DISTINCT lan_kod, lan_name FROM panel;

-- Huvudvyn: panelen med båda indexen bredvid varandra.
CREATE OR REPLACE VIEW kommun_ar AS
SELECT p.kommun_kod, p.kommun_name, p.lan_name, p.year,
       p.tax_base_per_capita,
       p.tax_base_index_riket          AS scb_index_viktat,
       s.relative_position             AS vart_index_oviktat,
       s.drift_1y, s.drift_3y, s.drift_5y, s.drift_10y,
       p.unemployment_rate, p.edu_share, p.dependency_ratio, p.population_growth_pct
FROM panel p
JOIN position s USING (kommun_kod, year);
