---
type: Metric
title: Denuncias Registradas (Conteo Absoluto)
description: Conteo anual de denuncias recibidas por la Policía Boliviana según tipología, territorio o perfil demográfico.
tags:
- metrica
- denuncias
- conteo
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
      es: Denuncias Registradas (Conteo Absoluto)
      en: Registered Crime Reports (Absolute Count)
    alt_label:
      es:
      - Conteo de Denuncias
      - Volumen Absoluto OBSCD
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
    path: /rules/no_doble_conteo.md
  - predicate: skos:relatedMatch
    ref: qudt:NUM
---

# Denuncias Registradas (Conteo Absoluto)

## Definición Operativa

Mide el número absoluto de denuncias registradas (`unidad_id = 'numero'`) en [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dossier] conforme a [dim_unidades](../classifications/dim_unidades.md)[^src-unidades] y [Vocabulario de Unidades de Medida](../concepts/unidades_medida.md).

$$\text{Denuncias}(t, g, c) = \sum_{i \in (t, g, c)} \text{valor}_i \quad \text{con } \texttt{es\_total} = \text{FALSE}$$

## Regla de Agregación

- Filtre siempre `unidad_id = 'numero'` y `es_total = FALSE`.
- En tablas con filas padre numéricas (`nivel = 0` y `nivel = 1`), seleccione un único `nivel` para evitar duplicación. Véase [Regla de No Doble Conteo](../rules/no_doble_conteo.md).
- Verifique `sujeto_estadistico` antes de comparar `hecho_denunciado` con `victima` o `sindicado`.

[^src-dossier]: Dataset principal `obscd_dossier`.
[^src-unidades]: Clasificador `dim_unidades` (`unidad_id = 'numero'`).
