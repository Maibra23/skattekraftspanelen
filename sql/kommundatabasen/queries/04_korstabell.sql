-- Fråga: hur fördelar sig kommunerna över KRI-klass och boendeklass?
-- SQL: PIVOT som korstabell för senaste gemensamma året.
PIVOT (SELECT kri_klass, shai_klass FROM kommunprofil WHERE year = 2024)
ON shai_klass IN ('Hög', 'Medel', 'Låg')
USING count(*)
GROUP BY kri_klass
ORDER BY kri_klass;
