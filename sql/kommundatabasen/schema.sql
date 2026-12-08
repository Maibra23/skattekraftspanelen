-- Kommundatabasen: tre projekt om samma 290 kommuner i en databas.
-- Platshållarna {KRI}, {SHAI}, {SKATT_PANEL} och {SKATT_POSITION} fylls i av
-- build_kommundatabasen.py med lokala sökvägar eller adresser på GitHub.

CREATE OR REPLACE TABLE kri AS
SELECT municipality_code AS kommun_kod, municipality_name AS kommun_name, year,
       kri_score, rank AS kri_rank, risk_class AS kri_klass
FROM read_parquet('{KRI}');

CREATE OR REPLACE TABLE shai AS
SELECT region_code AS kommun_kod, year,
       version_c AS boendekostnad_pct_av_inkomst, rank_c AS shai_rank,
       CASE risk_c WHEN 'hog' THEN 'Hög' WHEN 'medel' THEN 'Medel' WHEN 'lag' THEN 'Låg' END AS shai_klass
FROM read_parquet('{SHAI}');

CREATE OR REPLACE TABLE skattekraft AS
SELECT p.kommun_kod, p.lan_name, p.year, p.tax_base_per_capita,
       s.relative_position AS skattekraftsindex, s.drift_5y AS forflyttning_5_ar
FROM read_parquet('{SKATT_PANEL}') p
JOIN read_parquet('{SKATT_POSITION}') s USING (kommun_kod, year);

-- En rad per kommun och år där alla tre projekten har data (2014 till 2024).
CREATE OR REPLACE VIEW kommunprofil AS
SELECT k.kommun_kod, k.kommun_name, t.lan_name, k.year,
       k.kri_score, k.kri_rank, k.kri_klass,
       h.boendekostnad_pct_av_inkomst, h.shai_rank, h.shai_klass,
       t.skattekraftsindex, t.forflyttning_5_ar
FROM kri k
JOIN shai h        USING (kommun_kod, year)
JOIN skattekraft t USING (kommun_kod, year);
