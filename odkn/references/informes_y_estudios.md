---
type: Reference
title: Informes Analíticos, Observatorios Comparados y Bibliografía Verificada
description: Catálogo de los 6 informes analíticos del repositorio OBSCD, sus tablas derivadas, la matriz de 38 observatorios
  comparados y las 28 referencias académicas verificadas.
tags:
- informes
- estudios
- observatorios
- bibliografia
- auditoria
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
sources:
- id: repo-reports
  resource: https://github.com/andres-chirinos/obscd/blob/main/reports/INFORME_INTEGRADO_OBSCD.md
  title: Informe Integrado OBSCD (2019–2025p)
- id: src-dossier
  resource: /datasets/obscd_dossier.md
  title: E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)
x-odkn:
  labels:
    pref_label:
      es: Informes Analíticos y Bibliografía OBSCD
      en: OBSCD Analytical Reports and Verified Bibliography
  relations:
  - predicate: skos:related
    path: /references/metodologia_fuentes.md
  - predicate: skos:related
    path: /concepts/seguridad_ciudadana.md
---

# Informes Analíticos, Observatorios Comparados y Bibliografía Verificada

Síntesis documental de los informes analíticos construidos sobre [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dossier] y publicados en la carpeta `reports/` del repositorio[^repo-reports].

## Informes Analíticos del Repositorio (6 documentos)

| Informe | Alcance Principal | Enlace en Repositorio |
| :--- | :--- | :--- |
| `01_metricas_departamentales.md` | Nivel nacional (`BO`), 9 departamentos (`BO-B`–`BO-T`), 11 series delictivas, capacidad policial 2024 y comparativo UNODC ALC. | [Ver informe](https://github.com/andres-chirinos/obscd/blob/main/reports/01_metricas_departamentales.md) |
| `02_metricas_municipales.md` | Distribución, dinámica temporal y concentración espacial municipal (capitales, El Alto y resto de municipios, 2019–2025p). | [Ver informe](https://github.com/andres-chirinos/obscd/blob/main/reports/02_metricas_municipales.md) |
| `03_estudios_y_observatorios_comparados.md` | Contraste institucional del OBSCD frente a 38 observatorios, encuestas de victimización y estándares internacionales (UNODC ICCS, OEA, BID, INEGI, DANE, etc.). | [Ver informe](https://github.com/andres-chirinos/obscd/blob/main/reports/03_estudios_y_observatorios_comparados.md) |
| `04_revision_bibliografica_academica.md` | Revisión sistemática de 28 fuentes académicas verificadas sobre seguridad ciudadana, violencia de género, cifra negra y análisis espacial en Bolivia y ALC. | [Ver informe](https://github.com/andres-chirinos/obscd/blob/main/reports/04_revision_bibliografica_academica.md) |
| `05_auditoria_calidad.md` | Auditoría independiente de calidad y reproducibilidad sobre datos, scripts de análisis e informes (dictamen APROBADO). | [Ver informe](https://github.com/andres-chirinos/obscd/blob/main/reports/05_auditoria_calidad.md) |
| `INFORME_INTEGRADO_OBSCD.md` | Síntesis ejecutiva integrada de hallazgos departamentales, municipales y revisión comparada. | [Ver informe](https://github.com/andres-chirinos/obscd/blob/main/reports/INFORME_INTEGRADO_OBSCD.md) |

## Tablas Analíticas Derivadas y Catálogos Bibliográficos (`reports/tables/`)

- **Paneles territoriales:** `metricas_departamentales_resumen.csv` (110 × 37), `metricas_municipales_completas.csv` (500 × 30), `metricas_capitales_y_el_alto.csv` (110 × 47), `resumen_municipios_cobertura.csv` (114 × 20), `concentracion_espacial_municipal.csv` (243 × 16).
- **Anomalías y capacidad policial:** `anomalias_y_perfiles_departamentales.csv` (712 × 11) y `capacidad_policial_departamental_2024.csv` (10 × 26).
- **Evidencia comparada y bibliografía:** `matriz_observatorios_comparados.csv` (38 observatorios/sistemas) y `bibliografia_academica_verificada.csv` (28 referencias académicas verificadas).

[^repo-reports]: Informe Integrado OBSCD en el repositorio oficial (`reports/INFORME_INTEGRADO_OBSCD.md`).
[^src-dossier]: Dataset base `obscd_dossier` del E-Dossier OBSCD.
