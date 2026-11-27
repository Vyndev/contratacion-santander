-- Contratos y valor por año, con la participación de la contratación directa.
SELECT
    anio,
    count(*)                                                    AS contratos,
    sum(valor) / 1e9                                            AS valor_mm,
    avg(CASE WHEN modalidad = 'Contratación directa' THEN 1 ELSE 0 END) AS pct_directa_n,
    sum(valor) FILTER (WHERE modalidad = 'Contratación directa') / sum(valor) AS pct_directa_valor,
    avg(CASE WHEN competitiva THEN 1 ELSE 0 END)                AS pct_competitiva_n
FROM v_contratos
GROUP BY anio
ORDER BY anio;
