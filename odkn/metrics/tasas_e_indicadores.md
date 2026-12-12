---
type: Metric
title: Tasas, Densidades y Promedios Diarios
description: Indicadores normalizados por población (100k o 1k hab.), superficie (100 o 1000 km²) y tiempo (365 días).
tags:
- metrica
- tasas
- densidad
- indicadores
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
sources:
- id: src-dossier
  resource: /datasets/obscd_dossier.md
  title: E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)
- id: src-unidades
  resource: /classifications/dim_unidades.md
  title: Clasificador de Unidades de Medida (dim_unidades)
x-odkn:
  labels:
    pref_label:
      es: Tasas, Densidades y Promedios Diarios
      en: Rates, Spatial Densities and Daily Averages
    alt_label:
      es:
      - Tasa por 100.000 habitantes
      - Densidad por km²
      - Promedio diario
  lineage:
  - relation: prov:wasDerivedFrom
    path: /datasets/obscd_dossier.md
    title: Dataset consolidado obscd_dossier
  - relation: prov:used
    path: /classifications/dim_unidades.md
    title: Clasificador de unidades dim_unidades
  relations:
  - predicate: skos:related
    path: /concepts/unidades_medida.md
  - predicate: skos:related
    path: /rules/datos_preliminares_2025.md
---

# Tasas, Densidades y Promedios Diarios

## Fórmulas de Referencia (Apartado 13 e Internacional)

Extraídos de [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dossier] y clasificados por `unidad_id` en [dim_unidades](../classifications/dim_unidades.md)[^src-unidades]:

- **Tasa por 100.000 habitantes (`tasa_100k_hab`):**
  $$\text{Tasa}_{100\text{k}} = \frac{\text{Denuncias}}{\text{Población proyectada INE}} \times 100\,000$$
- **Densidad territorial (`tasa_100_km2`, `tasa_1000_km2`):**
  $$\text{Densidad}_k = \frac{\text{Denuncias}}{\text{Superficie (km}^2\text{)}} \times k$$
- **Promedio diario (`promedio_diario_anual`):**
  $$\text{Denuncias por día} = \frac{\text{Denuncias anuales}}{365}$$

> [!NOTE] Cambio de Base Poblacional (2024+)
> A partir de la gestión 2024, el OBSCD calcula las tasas poblacionales usando la proyección INE revisión 2025. Véase [Datos Preliminares 2025](../rules/datos_preliminares_2025.md) y [Vocabulario de Unidades de Medida](../concepts/unidades_medida.md).

[^src-dossier]: Dataset principal `obscd_dossier`.
[^src-unidades]: Clasificador `dim_unidades` de tasas, densidades y promedios.
