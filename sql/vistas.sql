-- Vista base: contratos con fecha válida desde 2021.
CREATE OR REPLACE VIEW v_contratos AS
SELECT * FROM contratos WHERE anio >= 2021 AND valor > 0;
