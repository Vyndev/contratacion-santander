-- Concentración de proveedores (personas jurídicas) por entidad.
-- HHI = suma de cuotas al cuadrado (0 a 10 000). Más de 2 500 se considera alta concentración.
WITH por_proveedor AS (
    SELECT entidad, id_proveedor, any_value(proveedor) AS proveedor, sum(valor) AS valor
    FROM v_contratos
    WHERE tipo_proveedor = 'Persona jurídica'
    GROUP BY entidad, id_proveedor
),
cuotas AS (
    SELECT *, valor / sum(valor) OVER (PARTITION BY entidad) AS cuota
    FROM por_proveedor
)
SELECT
    entidad,
    count(*)                              AS proveedores,
    sum(valor) / 1e9                      AS valor_mm,
    round(sum(power(100 * cuota, 2)))     AS hhi,
    max(cuota)                            AS cuota_mayor,
    arg_max(proveedor, cuota)             AS proveedor_mayor
FROM cuotas
GROUP BY entidad
HAVING sum(valor) >= $valor_minimo AND count(*) >= 5
ORDER BY hhi DESC
LIMIT $limite;
