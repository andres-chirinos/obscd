---
type: Concept
title: Columnas de Contexto Temático y Geográfico
description: Metadatos de apartado, ámbito territorial, títulos y fuentes institucionales
  heredados del E-Dossier OBSCD.
tags:
- contexto
- fuentes
- ambito
status: stable
generated:
  by: process:obscd-etl
  at: '2026-11-27T04:27:44Z'
verified:
- by: process:unpivotr-invertibility
  at: '2026-11-27T04:27:44Z'
---

# Columnas de Contexto Temático y Geográfico

## Diccionario de Columnas

| Columna | Tipo | Descripción |
| :--- | :--- | :--- |
| `apartado` / `apartado_id` | `STRING` | Sección temática principal del E-Dossier (01 al 13) y su slug normalizado. |
| `subapartado` | `STRING` | Subsección departamental (`3.2 Estadísticas departamentales`..`11.2`). |
| `ambito` / `ambito_id` | `STRING` | Cobertura geográfica del cuadro (`BOLIVIA`, los 9 departamentos o `AMÉRICA LATINA Y EL CARIBE`). |
| `ambito_iso` | `STRING` | Código ISO 3166-2:BO (`BO-H`..`BO-N`), `BO` o `ALC`. |
| `ambito_ine_depto` | `STRING` | Código departamental del INE (`01`–`09`) o `00` para nivel nacional. |
| `ambito_uri` | `URI` | URI Wikidata del ámbito geográfico del cuadro. |
| `titulo` | `STRING` | Título completo del cuadro estadístico. |
| `fuente` | `STRING` | Fuente estadística primaria (`Policía Boliviana.` o `UNODC.`). |
| `elaboracion` | `STRING` | Institución compiladora (`OBSCD.`). |
