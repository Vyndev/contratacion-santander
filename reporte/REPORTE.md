# Contratación pública en Santander: reporte automático

*Generado el 2026-11-30 a partir de SECOP II (datos.gov.co). Se regenera cada semana.*

**Alcance:** 240.645 contratos con valor mayor que cero firmados entre 2021-01-01 y 2026-11-28 por entidades de Santander, por $21.834 mil millones.

## Hallazgos principales

1. **La contratación directa es la regla en número, no en valor.** El 82,1 % de los contratos son directos, pero suman el 34,8 % del valor: casi todos son contratos de prestación de servicios con personas (mediana de 13,9 millones).
2. **La Ley de Garantías se ve en los datos.** En enero de 2022 se firmaron 13.645 contratos directos con personas, y entre febrero y junio, en promedio 484 al mes. En 2026 se repite el patrón. Las entidades adelantan la contratación de todo el año antes de que entre la restricción.
3. **Pocas entidades concentran el gasto.** Las diez entidades de la tabla de abajo suman el 72,6 % del valor.
4. **755 contratos con empresas tienen al menos una señal para revisar** (detalle en [`senales.csv`](senales.csv)).

![Contratación directa con personas por mes](garantias.png)

![Valor por modalidad](modalidades.png)

## Evolución anual

| Año   | Contratos   | Valor               | % directa (número)   | % directa (valor)   |
|:------|:------------|:--------------------|:---------------------|:--------------------|
| 2021  | 23.519      | $2.559 mil millones | 88,5 %               | 58,9 %              |
| 2022  | 38.076      | $3.527 mil millones | 86,4 %               | 24,8 %              |
| 2023  | 42.246      | $3.834 mil millones | 81,2 %               | 26,0 %              |
| 2024  | 39.905      | $3.574 mil millones | 77,6 %               | 29,8 %              |
| 2025  | 47.409      | $4.909 mil millones | 79,7 %               | 37,3 %              |
| 2026  | 49.490      | $3.430 mil millones | 82,6 %               | 38,5 %              |

## Entidades con mayor valor contratado

| Entidad                                                                   | Contratos   | Valor               | % directa (número)   | % competitiva (valor)   |
|:--------------------------------------------------------------------------|:------------|:--------------------|:---------------------|:------------------------|
| DEPARTAMENTO DE SANTANDER                                                 | 23.628      | $4.728 mil millones | 93,6 %               | 59,4 %                  |
| MUNICIPIO DE BUCARAMANGA                                                  | 24.677      | $2.880 mil millones | 94,2 %               | 43,0 %                  |
| ALCALDIA DISTRITAL BARRANCABERMEJA                                        | 28.158      | $1.741 mil millones | 95,6 %               | 46,1 %                  |
| ALCALDIA DE FLORIDABLANCA                                                 | 15.185      | $1.423 mil millones | 97,0 %               | 30,6 %                  |
| ICBF REGIONAL SANTANDER                                                   | 4.029       | $1.389 mil millones | 60,8 %               | 0,6 %                   |
| E.S.E HOSPITAL UNIVERSITARIO DE SANTANDER                                 | 2.026       | $1.313 mil millones | 0,0 %                | 0,0 %                   |
| MUNICIPIO DE PIEDECUESTA                                                  | 11.046      | $695 mil millones   | 92,4 %               | 42,8 %                  |
| CORPORACIÓN AUTÓNOMA REGIONAL PARA LA DEFENSA DE LA MESETA DE BUCARAMANGA | 4.484       | $622 mil millones   | 93,9 %               | 73,2 %                  |
| BANCO INMOBILIARIO DE FLORIDABLANCA                                       | 581         | $547 mil millones   | 87,3 %               | 98,5 %                  |
| ALCALDIA MUNICIPIO DE GIRON SANTANDER                                     | 5.798       | $515 mil millones   | 96,0 %               | 8,0 %                   |

## Concentración de proveedores

Índice de Herfindahl-Hirschman (HHI) de lo que cada entidad contrata con personas jurídicas, para entidades con más de $5 mil millones. Un HHI mayor que 2.500 indica alta concentración. En entidades pequeñas o de servicios públicos (aseo, acueducto) la concentración puede deberse a que hay un solo operador posible.

| Entidad                                                               | Proveedores   | Valor con empresas   | HHI   | Proveedor principal                           | Cuota   |
|:----------------------------------------------------------------------|:--------------|:---------------------|:------|:----------------------------------------------|:--------|
| BANCO INMOBILIARIO DE FLORIDABLANCA                                   | 51            | $536 mil millones    | 8.001 | ILULED COLOMBIA S.A.S                         | 89,3 %  |
| MUNICIPIO DE PINCHOTE                                                 | 72            | $97 mil millones     | 7.737 | ECOSANGIL SAS ESP                             | 87,9 %  |
| EMPRESA MUNICIPAL DE ASEO ALCANTARILLADO Y ACUEDUCTO DE FLORIDABLANCA | 21            | $24 mil millones     | 7.263 | SERVICIOS INDUSTRIALES DE BARRANCABERMEJA SAS | 84,7 %  |
| UNIDAD PRESTADORA DE SALUD SANTANDER                                  | 83            | $95 mil millones     | 6.371 | LH S.A.S                                      | 79,6 %  |
| AGUAS DEL SOCORRO S.A. E.S.P.                                         | 21            | $11 mil millones     | 5.531 | CONSORCIO AGUA POTABLE SOCORRO                | 73,7 %  |
| E.S.E. HOSPITAL INTEGRADO SAN JUAN DE CIMITARRA                       | 18            | $5 mil millones      | 3.067 | INSOSALUD                                     | 52,1 %  |
| INSTITUTO FINANCIERO PARA EL DESARROLLO DE SANTANDER                  | 52            | $6 mil millones      | 2.753 | UNIÓN TEMPORAL RECAUDOS LA PUNTA 2025         | 51,1 %  |
| ALCALDIA MUNICIPIO DE GIRON SANTANDER                                 | 169           | $425 mil millones    | 2.332 | CORPORACIN CRECER EDUCADOS                    | 45,2 %  |
| CLÍNICA GIRÓN ESE                                                     | 56            | $61 mil millones     | 2.296 | GIROSALUD IPS SAS                             | 42,2 %  |
| CASA  DE LA CULTURA PIEDRA DEL SOL DEL MUNICIPIO DE  FLORIDABLANCA-   | 21            | $17 mil millones     | 2.281 | CENFER S.A.                                   | 40,2 %  |

## Señales para revisar

Son reglas simples sobre contratos con personas jurídicas. **No son indicios de irregularidad**: marcan contratos que merecen una segunda mirada.

| Señal | Regla | Contratos |
|---|---|---|
| Directa de alto valor | Contratación directa por más de $1 mil millones | 582 |
| Valor atípico | Más de 3 desviaciones estándar (en logaritmo) sobre el valor típico de su tipo y modalidad | 94 |
| Adición larga | Días adicionados mayores que la duración original | 122 |
| Proveedor dominante | El proveedor concentra más del 50 % de lo contratado con empresas por la entidad | 15 |

## Notas de método

- Fuente: [SECOP II - Contratos Electrónicos](https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Contratos-Electr-nicos/jbjy-vk9h), filtrado por departamento = Santander.
- Las modalidades se agrupan en siete categorías; "competitiva" incluye mínima cuantía, selección abreviada, concurso de méritos y licitación pública.
- Los contratistas personas naturales se seudonimizan (hash con sal) y no se publican sus nombres.
- El año en curso está incompleto.
