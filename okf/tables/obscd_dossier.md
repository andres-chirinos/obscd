---
type: Table
title: Tabla de Hechos obscd_dossier
description: Tabla central en formato tidy con 56,434 observaciones normalizadas y
  trazabilidad de celda Excel.
resource: ../../data/processed/obscd_dossier.parquet
tags:
- hechos
- parquet
- csv
- unpivotr
status: stable
generated:
  by: process:obscd-etl
  at: '2026-11-27T04:27:44Z'
verified:
- by: process:unpivotr-invertibility
  at: '2026-11-27T04:27:44Z'
---

# Tabla de Hechos `obscd_dossier`

> [!INFO] Distribución Física
> Disponible en `data/processed/obscd_dossier.parquet` y `data/processed/obscd_dossier.csv` (56,434 filas × 39 columnas).

## Esquema Completo

| Columna | Tipo | Descripción |
| :--- | :--- | :--- |
| `valor` | `NUMBER` | Valor numérico observado (conteo absoluto, tasa, densidad, porcentaje o superficie). |
| `id` | `STRING` | Identificador único determinista de la serie estadística. |
| `fecha` | `DATE` | Fecha canónica ISO de referencia del periodo (YYYY-01-01 para series anuales). |
| `anio` | `INTEGER` | Año calendario de la observación. |
| `periodo` | `STRING` | Periodo textual normalizado (YYYY). |
| `preliminar` | `BOOLEAN` | Indica si la columna origen corresponde a cifras preliminares marcadas con (p). |
| `cuadro` | `STRING` | Código del cuadro o gráfico OBSCD; clave foránea hacia dim_cuadros. |
| `apartado` | `STRING` | Título del apartado temático principal del E-Dossier. |
| `apartado_id` | `STRING` | Slug canónico del apartado temático. |
| `subapartado` | `STRING` | Subapartado departamental cuando aplica (vacío en cuadros nacionales). |
| `ambito` | `STRING` | Ámbito geográfico textual declarado en el título del cuadro. |
| `ambito_id` | `STRING` | Identificador normalizado del ámbito geográfico. |
| `ambito_iso` | `STRING` | Código estándar ISO 3166-2:BO (BO-H..BO-N), BO o ALC. |
| `ambito_ine_depto` | `STRING` | Código departamental INE (01–09) o nacional (00). |
| `ambito_uri` | `STRING` | URI ontológica Wikidata del ámbito geográfico. |
| `dimension` | `STRING` | Encabezado original de la dimensión de desglose en la columna A. |
| `dimension_id` | `STRING` | Dimensión analítica normalizada (unifica Municipio y Capitales en 'municipio'). |
| `sujeto_estadistico` | `STRING` | Sujeto medido por el cuadro (permite cruzar víctima vs sindicado). |
| `categoria` | `STRING` | Ruta jerárquica cruda extraída con unpivotr (Padre > Hijo). |
| `categoria_padre` | `STRING` | Categoría padre cruda en tablas jerárquicas. |
| `categoria_hoja` | `STRING` | Etiqueta cruda de la fila en la hoja Excel. |
| `categoria_normalizada` | `STRING` | Etiqueta jerárquica normalizada (Unicode NFC, sin notas al pie ni variantes de mayúsculas). |
| `categoria_hoja_normalizada` | `STRING` | Etiqueta hoja normalizada lista para visualización y agrupación. |
| `categoria_concepto_id` | `STRING` | Clave categórica canónica cruzable entre tablas e instituciones (ej. BO-S:SANTA_CRUZ_DE_LA_SIERRA, SEXO:F\|EDAD:00_17, DELITO:FEMINICIDIO). |
| `categoria_codigo_estandar` | `STRING` | Código de estándar externo (ISO 3166-2:BO, ISO 3166-1 alpha-3, ISO 5218 M/F/U, mes 01-12, día 1-7). |
| `categoria_concepto_uri` | `STRING` | URI semántica Wikidata o DatosBolivia del concepto categórico. |
| `nivel` | `INTEGER` | Profundidad jerárquica en la columna A (0 raíz, 1 subcategoría). |
| `es_total` | `BOOLEAN` | Indica si la fila representa un total agregado (TOTAL, Total o NACIONAL). Filtrar FALSE al sumar. |
| `columna_header` | `STRING` | Encabezado textual original de la columna en Excel. |
| `unidad` | `STRING` | Unidad de medida declarada en el cuadro. |
| `unidad_id` | `STRING` | Identificador canónico de unidad; clave foránea hacia dim_unidades. |
| `unidad_uri` | `STRING` | URI ontológica QUDT o DatosBolivia de la unidad de medida. |
| `titulo` | `STRING` | Título completo oficial del cuadro o gráfico. |
| `fuente` | `STRING` | Institución fuente declarada al pie (Policía Boliviana. / UNODC.). |
| `elaboracion` | `STRING` | Institución responsable de la elaboración (OBSCD.). |
| `hoja` | `STRING` | Nombre de la hoja en el libro Excel original. |
| `archivo` | `STRING` | Nombre del archivo .xlsx fuente. |
| `excel_row` | `INTEGER` | Fila original base-1 en Excel (trazabilidad e invertibilidad). |
| `excel_col` | `INTEGER` | Columna original base-1 en Excel (trazabilidad e invertibilidad). |

## Conceptos Semánticos Relacionados

* [Identificadores y Claves Cruzables](../concepts/columns/identificadores_y_claves.md)
* [Medidas, Unidades y Agregación](../concepts/columns/medidas_y_unidades.md)
* [Contexto Temático y Geográfico](../concepts/columns/contexto_institucional.md)
* [Trazabilidad e Invertibilidad Excel](../concepts/columns/trazabilidad_excel.md)
