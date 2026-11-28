---
okf_version: "0.2"
---

# OBSCD E-Dossier — Paquete de Conocimiento OKF v0.2

Paquete autoexplicativo de datos abiertos sobre seguridad ciudadana en Bolivia (556 cuadros, 56,434 observaciones, 2019–2025).

```mermaid
flowchart TD
  D["datasets/obscd_dossier.md"] --> T["tables/obscd_dossier.md + dim_*.md"]
  D --> R["references/joins & metrics & metodologia"]
  T --> C["concepts/columns/*.md"]
  T --> V["concepts/dimensions/*.md"]
  R --> V
```

## Datasets

* [E-Dossier de Seguridad Ciudadana (OBSCD)](datasets/obscd_dossier.md) - Dataset consolidado, contrato Frictionless y linaje criptográfico.

## Tablas (Esquema Estrella)

* [Tablas del Paquete](tables/) - `obscd_dossier`, `dim_cuadros`, `dim_territorios`, `dim_delitos`, `dim_demografia`, `dim_tiempo`, `dim_unidades`.

## Conceptos y Taxonomías Cruzables

* [Conceptos del Paquete](concepts/) - Diccionarios completos de columnas y valores categóricos armonizados.

## Referencias Metodológicas y Cruces

* [Referencias y Guías SQL](references/) - Fuentes, notas al pie, fórmulas y recetas de cruce interno y externo.

## Registro de Cambios

* [Historial de Actualizaciones](log.md) - Bitácora cronológica del paquete OKF.
