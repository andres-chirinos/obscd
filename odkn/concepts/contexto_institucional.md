---
type: Concept
title: Columnas de Contexto Temático y Geográfico
description: Metadatos de apartado, ámbito territorial, títulos y fuentes institucionales heredados del E-Dossier OBSCD.
tags:
- contexto
- fuentes
- ambito
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
x-odkn:
  labels:
    pref_label:
      es: Contexto Institucional y Geográfico
      en: Institutional and Geographic Context
    alt_label:
      es:
      - Apartados E-Dossier
      - Fuentes Institucionales OBSCD
  relations:
  - predicate: skos:related
    path: /classifications/dim_cuadros.md
  - predicate: skos:related
    path: /variables/ambito_id.md
  - predicate: skos:related
    path: /references/metodologia_fuentes.md
---

# Columnas de Contexto Temático y Geográfico

## Semántica de Metadatos de Cuadro

- `apartado` / `apartado_id`: Sección temática principal del E-Dossier (01 al 13) y su slug normalizado.
- `subapartado`: Subsección departamental (`3.2 Estadísticas departamentales`..`11.2`).
- `ambito` / [`ambito_id`](../variables/ambito_id.md): Cobertura geográfica del cuadro (`BOLIVIA`, los 9 departamentos o `AMÉRICA LATINA Y EL CARIBE`).
- `ambito_iso`: Código ISO 3166-2:BO (`BO-H`..`BO-N`), `BO` o `ALC`.
- `ambito_ine_depto`: Código departamental del INE (`01`–`09`) o `00` para nivel nacional.
- `ambito_uri`: URI Wikidata del ámbito geográfico del cuadro.
- `titulo`: Título completo del cuadro estadístico.
- `fuente`: Fuente estadística primaria (`Policía Boliviana.` o `UNODC.`).
- `elaboracion`: Institución compiladora (`OBSCD.`).

Véase [dim_cuadros](../classifications/dim_cuadros.md) y [Metodología, Fuentes y Notas al Pie](../references/metodologia_fuentes.md).
