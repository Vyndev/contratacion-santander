-- Entidades con mayor valor contratado y su perfil de contratación.
SELECT
    entidad,
    count(*)                                                     AS contratos,
    sum(valor) / 1e9                                             AS valor_mm,
    avg(CASE WHEN modalidad = 'Contratación directa' THEN 1 ELSE 0 END) AS pct_directa_n,
    coalesce(sum(valor) FILTER (WHERE competitiva), 0) / sum(valor) AS pct_competitiva_valor,
    count(DISTINCT id_proveedor)                                 AS proveedores
FROM v_contratos
GROUP BY entidad
ORDER BY valor_mm DESC
LIMIT $limite;
