-- Contratos directos con personas naturales por mes.
-- La Ley de Garantías (Ley 996 de 2005) restringe la contratación directa en los
-- cuatro meses previos a las elecciones presidenciales (2022 y 2026).
SELECT
    date_trunc('month', fecha_firma)::DATE AS mes,
    count(*)                               AS contratos
FROM v_contratos
WHERE modalidad = 'Contratación directa'
  AND tipo_proveedor = 'Persona natural'
GROUP BY ALL
ORDER BY mes;
