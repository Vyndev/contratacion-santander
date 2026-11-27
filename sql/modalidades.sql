-- Distribución por modalidad: número, valor y valor mediano.
SELECT
    modalidad,
    count(*)                         AS contratos,
    sum(valor) / 1e9                 AS valor_mm,
    sum(valor) / sum(sum(valor)) OVER () AS pct_valor,
    median(valor) / 1e6              AS mediana_millones
FROM v_contratos
GROUP BY modalidad
ORDER BY valor_mm DESC;
