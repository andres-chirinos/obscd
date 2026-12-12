# Registro de Curación

## 2026-12-12
- **Migración ODKN v0.3/v0.4 (`obscd-etl/0.4`):** Generación del bundle completo `odkn/` conforme a OKF v0.3 y ODKN v0.3/v0.4 (556 cuadros, 56,434 observaciones) con contratos Frictionless v2.0 + ODCS v3.2.0, 6 clasificaciones locales CSV, 11 variables Contract-First + `## Schema Index`, 4 cómputos `Attested Computation` (DuckDB), 3 reglas normativas, descriptores Capa 2 (`.odkn/access/`), políticas Capa 3 (`.odkn/policy/` + ODRL JSON-LD) y manifiesto `.odkn/manifest.json`.
- **Capa Analítica Subnacional (`obscd-etl/0.4`):** Incorporación de datasets analíticos derivados (metricas_departamentales, metricas_municipales) en `odkn/datasets/` con contratos Table Schema v2.0 y linaje PROV-O hacia `datasets/obscd_dossier.md`.

## 2026-03-15
- **Analítica Subnacional y Tablero:** Incorporación de métricas departamentales y municipales reproducibles en `reports/tables/`, 6 informes analíticos auditados y revisión comparada de 38 observatorios y 28 referencias académicas.

## 2026-03-01
- **Extracción Biyectiva Inicial (`unpivotr`):** Des-pivoteo de los 556 libros Excel oficiales del E-Dossier OBSCD con verificación de invertibilidad del 100% (56,434 observaciones, 39 columnas) y armonización de 6 dimensiones en esquema estrella (`dim_cuadros`, `dim_territorios`, `dim_delitos`, `dim_demografia`, `dim_tiempo`, `dim_unidades`).
