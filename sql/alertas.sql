-- Señales para revisar en contratos con personas jurídicas. NO son indicios de
-- irregularidad: marcan contratos que merecen una segunda mirada.
--   directa_alto_valor : contratación directa por encima de $umbral_directa
--   valor_atipico      : valor más de 3 desviaciones (en log) sobre el típico de su tipo y modalidad
--   adicion_larga      : días adicionados mayores que la duración original
--   proveedor_dominante: el proveedor concentra más del 50 % de lo contratado con personas
--                        jurídicas por la entidad (entidades con más de $valor_minimo)
WITH base AS (
    SELECT *, ln(valor) AS lv
    FROM v_contratos
    WHERE tipo_proveedor = 'Persona jurídica'
),
estad AS (
    SELECT tipo_de_contrato, modalidad, avg(lv) AS media, stddev_samp(lv) AS de, count(*) AS n
    FROM base GROUP BY ALL
),
por_proveedor AS (
    SELECT entidad, id_proveedor, sum(valor) AS valor
    FROM base GROUP BY entidad, id_proveedor
),
cuotas AS (
    SELECT entidad, id_proveedor,
           valor / sum(valor) OVER (PARTITION BY entidad) AS cuota,
           sum(valor) OVER (PARTITION BY entidad)         AS total_entidad
    FROM por_proveedor
),
marcado AS (
    SELECT
        b.id_contrato, b.entidad, b.proveedor, b.modalidad, b.tipo_de_contrato, b.anio,
        b.valor, b.duracion_dias, b.dias_adicionados, b.objeto, b.url,
        coalesce(b.modalidad = 'Contratación directa' AND b.valor > $umbral_directa, false) AS directa_alto_valor,
        coalesce(e.n >= 30 AND e.de > 0 AND (b.lv - e.media) / e.de > 3, false) AS valor_atipico,
        coalesce(b.duracion_dias > 0 AND b.dias_adicionados > b.duracion_dias, false) AS adicion_larga,
        coalesce(c.cuota > 0.5 AND c.total_entidad > $valor_minimo, false) AS proveedor_dominante
    FROM base b
    JOIN estad e USING (tipo_de_contrato, modalidad)
    JOIN cuotas c USING (entidad, id_proveedor)
)
SELECT *,
    directa_alto_valor::INT + valor_atipico::INT + adicion_larga::INT + proveedor_dominante::INT AS senales
FROM marcado
WHERE directa_alto_valor OR valor_atipico OR adicion_larga OR proveedor_dominante
ORDER BY senales DESC, valor DESC;
