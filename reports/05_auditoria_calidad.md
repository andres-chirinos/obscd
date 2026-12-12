# Auditoría Independiente de Calidad — OBSCD E-Dossier (2019–2025p)

**Dictamen explícito:** **APROBADO** *(con 3 hallazgos menores editoriales/documentales no bloqueantes y contingencia de red `HTTP 503` documentada en verificación externa)*  
**Auditor:** `qa-auditor` (solo lectura sobre código, datos y entregables del enjambre)  
**Repositorio auditado:** `/workspace/obscd`  
**Alcance:** Scripts Python ([compute_dept_metrics.py](file:///workspace/obscd/analysis/compute_dept_metrics.py), [compute_muni_metrics.py](file:///workspace/obscd/analysis/compute_muni_metrics.py)), 9 tablas CSV en `reports/tables/` y 4 informes Markdown ([01_metricas_departamentales.md](file:///workspace/obscd/reports/01_metricas_departamentales.md), [02_metricas_municipales.md](file:///workspace/obscd/reports/02_metricas_municipales.md), [03_estudios_y_observatorios_comparados.md](file:///workspace/obscd/reports/03_estudios_y_observatorios_comparados.md), [04_revision_bibliografica_academica.md](file:///workspace/obscd/reports/04_revision_bibliografica_academica.md)).

---

## 1. Resumen Ejecutivo del Dictamen

Todas las pruebas de **reproducibilidad determinística**, **reconciliación independiente contra datos crudos** ([obscd_dossier.csv](file:///workspace/obscd/data/processed/obscd_dossier.csv), [dim_cuadros.csv](file:///workspace/obscd/data/processed/dimensiones/dim_cuadros.csv), [dim_territorios.csv](file:///workspace/obscd/data/processed/dimensiones/dim_territorios.csv)), **consistencia numérica entre Markdown y CSV**, **integridad estructural/bibliográfica interna** e **integridad del repositorio Git** se superaron sin errores numéricos, sin citas huérfanas y sin modificaciones a archivos previos del repositorio.

- **Reproducibilidad:** Ejecución limpia (`exit 0`) de ambos scripts con Python 3 estándar, todas las aserciones internas aprobadas y hashes `sha256sum` idénticos byte a byte tras re-ejecución (`diff_exit = 0`).
- **Exactitud contable y Directiva `#8` (Opción A):** Reconciliación `diff == 0` en 2019–2024 (`2.1.1`/`2.1.2` y `2.1.3` vs suma de 9 apartados), implementación exacta de la Opción A en `2025(p)` (`sum9 = 76,999` vs `77,063`, $\Delta = 64$; `sum9_cap = 52,268` vs `52,301`, $\Delta = 33$) y coincidencia exacta (`diff == 0`) en los **89 pares** de traslape municipal en `2019–2025`.
- **Cobertura territorial y excepciones:** Tratamiento explícito como `NA` (nunca `0`) en `BO-H` Apartado 09 para los 13 registros no capitales (incorporando `9.1.1.3` en `BO-H:SUCRE`), presencia exacta de las 114 entradas municipales de `dim_territorios.csv` en `resumen_municipios_cobertura.csv` y segregación rigurosa de `Resto de municipios` en los rankings nominales.
- **Cotejo Markdown vs CSV:** Coincidencia verificada en **45 cifras clave** puntuales y más de **440 celdas tabulares** en `01` y `02` (dentro del redondeo declarado a 2 decimales en tablas Markdown frente a 3–4 en CSV).
- **Contingencia externa `HTTP 503`:** El muestreo de verificación en línea vía `search_web` sobre 5 referencias académicas y 3 observatorios arrojó `HTTP 503 (No capacity available for model gemini-3.5-flash-lite on the server)` en las 8 consultas; la auditoría documental e interna de los 38 observatorios y las 28 referencias académicas cerró con **0 citas huérfanas** y **0 placeholders**.

---

## 2. Detalle de Verificaciones Ejecutadas

### 2.1 Reproducibilidad, Ejecución Limpia e Higiene de CSV

Se ejecutó `python3 /workspace/obscd/analysis/compute_dept_metrics.py && python3 /workspace/obscd/analysis/compute_muni_metrics.py` verificando hashes SHA-256 previos y posteriores sobre los 7 CSV numéricos generados:

| Prueba | Resultado | Evidencia observada |
| :--- | :---: | :--- |
| Código de salida e invariantes | **APROBADO** | Ambos scripts terminaron con código `0`; `status: OK` en salida JSON departamental y `ASSERTIONS PASSED` en salida municipal. |
| Reproducibilidad determinística | **APROBADO** | `diff -u` entre los hashes `sha256sum` antes y después de la re-ejecución retornó salida vacía (`DIFF_EXIT=0`). |
| Integridad estructural de los 9 CSV | **APROBADO** | Cero filas descuadradas; dimensiones exactas: `metricas_departamentales_resumen.csv` (110×37), `capacidad_policial_departamental_2024.csv` (10×26), `anomalias_y_perfiles_departamentales.csv` (712×11), `metricas_capitales_y_el_alto.csv` (110×47), `metricas_municipales_completas.csv` (500×30), `resumen_municipios_cobertura.csv` (114×20), `concentracion_espacial_municipal.csv` (243×16), `matriz_observatorios_comparados.csv` (38×12), `bibliografia_academica_verificada.csv` (28×11). |
| Valores `NaN`, `inf`, vacíos y placeholders | **APROBADO** | **0** ocurrencias de `NaN`, `inf`, `-inf`, celdas vacías `""` ni placeholders (`TODO`, `TBD`, `FIXME`, `XXX`, `example.com`, `placeholder`) en los 9 CSV y 4 informes Markdown. |
| Auditoría exhaustiva de valores `NA` | **APROBADO** | Cada `NA` en los CSV numéricos corresponde a: (a) denominador `0` en variaciones/CAGR/shares departamentales (p. ej. `BO-O` Avasallamientos con total `0` en `2019`, `2024`, `2025p`, y `BO-H` Avasallamientos `0` en `2019`); (b) vacío estructural `BO-H` Apartado 09 no capitales (13 filas); (c) `total_exacto_acs_*` en los 104 registros no capitales; (d) `share_depto_*` en `AGG:10_CIUDADES`; o (e) `pct_capital_mas_el_alto` fuera de `BO-L` (216 filas). |

---

### 2.2 Auditoría Independiente contra Datos Crudos (`obscd_dossier.csv`, `dim_cuadros.csv`, `dim_territorios.csv`)

Se escribió una rutina independiente en Python 3 estándar que reconstruyó las sumas, tendencias (Theil-Sen y Mann-Kendall con corrección de empates), cocientes de localización (LQ), tasas, capacidad policial y coberturas directamente desde los archivos fuente en `data/processed/`:

1. **Reconciliación departamental/nacional 2019–2024 vs 2025(p) (Opción A `#8`):**
   - **2019–2024:** Verificada igualdad exacta (`diff == 0`) entre la suma de los 9 apartados (`3.1.1.1`..`11.1.1.1`), `2.1.2` y `2.1.1` para los 9 departamentos (`BO-B`..`BO-T`) y Nacional (`BO`) en los 6 años.
   - **2025(p):** Confirmado `sum9` nacional = **`76,999`** frente a `2.1.2 = 77,063` y `2.1.1 = 77,063` (delta exacto **`64`**, coincidente con `2.1.1` Sexual `9,238` menos `5.1.1.1` revisado `*_0.xlsx` `9,174`), desglosado por departamento como `BO-S: +38`, `BO-L: +13`, `BO-C: +5`, `BO-O: +4`, `BO-P: +2`, `BO-T: +2` (`0` en `BO-B`, `BO-H`, `BO-N`), documentado en el bloque `reconciliacion_2025p_rev0` de [anomalias_y_perfiles_departamentales.csv](file:///workspace/obscd/reports/tables/anomalias_y_perfiles_departamentales.csv).
   - **Recálculo completo de `metricas_departamentales_resumen.csv` (110 filas):** `0` discrepancias en acumulados, Theil-Sen, Mann-Kendall ($\tau_b$, $p$) y LQ (`lq_2025p` calculado con `sum9 = 76,999`). Además, las tasas nacionales derivadas de población implícita para los apartados `09`, `10` y `11` coinciden dentro del redondeo (`< 0.02`) con el cuadro oficial `13.1.1.1`.

2. **Reconciliación capitales (`2.1.3`), 89 pares de traslape y cobertura municipal:**
   - **2019–2024:** Verificado `diff == 0` exacto entre la suma de `3.1.1.3`..`11.1.1.2` y `2.1.3` en las 10 ciudades.
   - **2025(p):** Confirmado `sum9_cap` = **`52,268`** frente a `2.1.3 = 52,301` (delta exacto **`33`**: `Santa Cruz de la Sierra +14`, `La Paz +9`, `El Alto +4`, `Oruro +4`, `Cochabamba +1`, `Tarija +1`). En [metricas_capitales_y_el_alto.csv](file:///workspace/obscd/reports/tables/metricas_capitales_y_el_alto.csv), `AGG:10_CIUDADES` reporta `v2025p = 52,268` y `share_nac_2025p_pct = 67.88%` (`52,268 / 76,999`), consistente con la Opción A.
   - **89 pares de traslape (`*.1.1.3`/`11.1.1.2` vs `*.2.<depto>.1.1`):** Verificada igualdad exacta (`diff == 0`) en los **89 pares** a lo largo de los **7 años (`2019–2025`)**, y verificado que los 80 cuadros `*.2.<depto>.1.1` suman exactamente al total departamental (`diff == 0`).
   - **Chuquisaca (`BO-H`) Apartado 09:** En [metricas_municipales_completas.csv](file:///workspace/obscd/reports/tables/metricas_municipales_completas.csv), `BO-H:SUCRE` incorpora la serie de `9.1.1.3` (`flag_bo_h_propiedad_na = False`) y los **13** registros no capitales (`12` municipios nominales + `BO-H:RESTO_DE_MUNICIPIOS`) presentan `NA` en todas las métricas numéricas (nunca `0`) con `flag_bo_h_propiedad_na = True`.
   - **114 filas de `resumen_municipios_cobertura.csv`:** Coincidencia 1:1 con las 114 entradas de `nivel_territorial == 'municipio'` en [dim_territorios.csv](file:///workspace/obscd/data/processed/dimensiones/dim_territorios.csv): `10` capitales+El Alto (`es_capital_o_el_alto = True`, únicas con `total_exacto_acs_*` poblado y `52,268` en `2025p`), `95` municipios nominales no capitales (`es_resto_municipios = False`, `total_exacto_acs_* = NA`) y `9` agregados `Resto de municipios` (`es_resto_municipios = True`, `total_exacto_acs_* = NA`).
   - **Segregación de `Resto de municipios` en `02_metricas_municipales.md`:** Las tablas de ranking de capitales (Secciones 3.1 y 3.2) y la tabla de municipios no capitales por tipología (Sección 4) **excluyen estrictamente** toda fila `Resto de municipios`. *(Véase Hallazgo Menor #2 sobre la fila `Agregado` en la tabla de descomposición de la anomalía 2025p en Sección 5).*

3. **Capacidad policial 2024 y quiebre poblacional INE REV 2025 vs Censo 2024:**
   - En [capacidad_policial_departamental_2024.csv](file:///workspace/obscd/reports/tables/capacidad_policial_departamental_2024.csv), la suma departamental y el agregado `BO` recuperan con exactitud entera **`31,468` efectivos policiales** y **`1,106` infraestructuras policiales** a partir de `13.5.1.1` y `13.7.1.1` sobre `1,098,581 km²`.
   - Confirmado el contraste entre la población base de los cuadros policiales `13.4.1.1`/`13.6.1.1` (Censo 2024 preliminar = **`11,312,620`** hab.) y la población implícita 2024 de `13.1.1.2` (INE REV 2025 = **`11,916,453`** hab., brecha `+5.34%`; salto 2023→2024 nacional `-2.08%`, Pando `-14.00%`). Recalculadas las correlaciones transversales de 2024 citadas en `01` §7.2: `tasa_acs` vs `servidores_1000_hab` oficial ($r = 0.1322$, $\rho = -0.0167$), recalculada INE REV 2025 ($r = 0.1083$, $\rho = 0.0000$) y vs `denuncias_acs_por_policia` ($r = 0.5635$, $\rho = 0.6000$).

---

### 2.3 Cotejo de Cifras Markdown vs CSV (`01` y `02`)

Se verificaron **45 cifras clave** puntuales y **todas las tablas numéricas principales** de [01_metricas_departamentales.md](file:///workspace/obscd/reports/01_metricas_departamentales.md) (Secciones 3, 4.1, 5 [180 valores LQ], 6.1, 7.1, 8.1, 8.2, 8.3) y [02_metricas_municipales.md](file:///workspace/obscd/reports/02_metricas_municipales.md) (Secciones 3.1, 3.2, 4 [26 municipios × 3 años], 5, 6.1). A continuación se documenta una muestra representativa de **28 cotejos clave** (todos con coincidencia exacta dentro del redondeo a 2 decimales en Markdown):

| # | Informe y métrica | Cifra en Markdown | Valor en CSV | Archivo CSV fuente | Estado |
| :-: | :--- | :--- | :--- | :--- | :---: |
| 1 | `01` §1: ACS nacional acumulado 2019–2025p | `515,561` | `515561` | `metricas_departamentales_resumen.csv` | Coincide |
| 2 | `01` §1/§3: ACS nacional 2019 / 2020 / 2024 / 2025p | `74,532 / 57,687 / 79,380 / 76,999` | `74532 / 57687 / 79380 / 76999` | `metricas_departamentales_resumen.csv` | Coincide |
| 3 | `01` §1/§3: ACS var. 19–24 / 19–25p / YoY 24–25p / CAGR 19–24 | `+6.50% / +3.31% / -3.00% / +1.27%` | `6.50 / 3.31 / -3.00 / 1.27` | `metricas_departamentales_resumen.csv` | Coincide |
| 4 | `01` §1/§3: ACS tasa 100k nacional 2024 → 2025p | `666.14 → 644.60` | `666.14 / 644.60` | `metricas_departamentales_resumen.csv` | Coincide |
| 5 | `01` §1/§4.1: La Paz ACS share 2025p y $\Delta$ 19–25p | `22.31%` (`+4.53 pp`) | `22.31` / `4.53` | `metricas_departamentales_resumen.csv` | Coincide |
| 6 | `01` §1/§4.1: Santa Cruz ACS share 2025p y $\Delta$ 19–25p | `36.51%` (`-3.86 pp`) | `36.51` / `-3.86` | `metricas_departamentales_resumen.csv` | Coincide |
| 7 | `01` §1/§4.1: Tasas ACS 2025p Tarija / Pando / SCZ / Oruro | `921.05 / 885.28 / 844.61 / 275.63` | `921.05 / 885.28 / 844.61 / 275.63` | `metricas_departamentales_resumen.csv` | Coincide |
| 8 | `01` §1/§3: Avasallamientos var. 19–25p y MK ($\tau, p$) | `-69.58%` (`-0.9048, p=0.0069`) | `-69.58 / -0.9048 / 0.0069` | `metricas_departamentales_resumen.csv` | Coincide |
| 9 | `01` §1/§3: Feminicidio var. 19–25p y MK ($\tau, p$) | `-28.45%` (`-0.8095, p=0.0163`) | `-28.45 / -0.8095 / 0.0163` | `metricas_departamentales_resumen.csv` | Coincide |
| 10 | `01` §5: Oruro LQ 2025p Vida / Trata / Feminicidio (24) | `6.25 / 2.65 / 5.17` | `6.249 / 2.648 / 5.174` | `metricas_departamentales_resumen.csv` | Coincide (redondeo 2 dec.) |
| 11 | `01` §6.1: Delitos contra la vida 2024 → 2025p (`+112.80%`) | `453 → 964` (`+511`) | `453 / 964` (`yoy=112.80`) | `metricas_departamentales_resumen.csv` | Coincide |
| 12 | `01` §6.1: Homicidio nacional 2024 → 2025p | `269 → 739` (`+174.7%`) | `269 / 739` (`174.72%`) | `anomalias_y_perfiles_departamentales.csv` | Coincide |
| 13 | `01` §6.2: Vida Ene–Ago 2025p vs 2024 (Nacional) | `733 vs 274` (`+167.52%`) | `733 / 274 / +459 / 167.52` | `anomalias_y_perfiles_departamentales.csv` | Coincide |
| 14 | `01` §7.1: Efectivos e infraestructuras nacionales 2024 | `31,468` / `1,106` | `31468` / `1106` | `capacidad_policial_departamental_2024.csv` | Coincide |
| 15 | `01` §7.1: Pob. Censo 2024 prelim. vs INE REV 2025 | `11,312,620` vs `11,916,453` (`-2.08%` 23→24) | `11312620 / 11916453 / -2.08` | `capacidad_policial_departamental_2024.csv` | Coincide |
| 16 | `01` §7.1/§7.2: Carga policial SCZ vs Oruro (ACS/pol, ACS/infra) | `5.80 / 139.93` vs `0.58 / 12.71` | `5.80 / 139.93` vs `0.58 / 12.71` | `capacidad_policial_departamental_2024.csv` | Coincide |
| 17 | `01` §8.2: Sexo Indeterminado en Vida `4.1.2.1` y día `*.1.1.5` | `23 → 105` y `7,595 → 2` | `23 / 105` (`obscd_dossier`) y `7595 / 2` | `anomalias_y_perfiles_departamentales.csv` | Coincide |
| 18 | `01` §8.3: UNODC 2024 tasas Bolivia (homicidio / sexual) | `3.65` (`28/29`) / `81.44` (`9/19`) | `3.65` (`rank=28/29`) / `81.44` (`rank=9/19`) | `anomalias_y_perfiles_departamentales.csv` | Coincide |
| 19 | `02` §1/§3.1: Total 10 Ciudades 2024 / 2025p y share nac. | `54,063 (68.11%)` / `52,268 (67.88%)` | `54063 (68.11)` / `52268 (67.88)` | `metricas_capitales_y_el_alto.csv` | Coincide |
| 20 | `02` §3.1: La Paz ACS Theil-Sen y MK $p$ (19–25p) | `+537.67` / `p = 0.0227` | `537.67` / `0.0227` | `metricas_capitales_y_el_alto.csv` | Coincide |
| 21 | `02` §3.1: Cochabamba y Trinidad ACS MK $p$ (19–25p) | `0.0163` / `0.0355` (`-47.00`/año) | `0.0163` / `0.0355` (`-47.00`) | `metricas_capitales_y_el_alto.csv` | Coincide |
| 22 | `02` §3.2: Cobija quiebre pob. 23→24 y tasa ACS 2024 | `-35.44%` / `2,136.32` | `-35.44` / `2136.32` | `metricas_capitales_y_el_alto.csv` | Coincide |
| 23 | `02` §3.2: Población implícita 10 ciudades 2023 → 2024 | `6,445,563 → 5,403,580` (`-16.17%`) | `6445563 → 5403580` (`-16.17`) | `metricas_capitales_y_el_alto.csv` | Coincide |
| 24 | `02` §3.3: Oruro ciudad Vida LQ 2024 → 2025p | `5.842 → 7.830` (`38.73/100k`) | `5.842 → 7.830` (`38.73`) | `metricas_capitales_y_el_alto.csv` | Coincide |
| 25 | `02` §4: Warnes / Sacaba / Yacuiba / Riberalta sumas parciales 2024 | `1,882 / 1,552 / 1,405 / 723` | `1882 / 1552 / 1405 / 723` | `resumen_municipios_cobertura.csv` | Coincide |
| 26 | `02` §4: Sacaba var. 19–24, Yacuiba 19–24, Riberalta YoY 24–25p | `+46.28% / +71.55% / +41.22%` | `46.28 / 71.55 / 41.22` | `resumen_municipios_cobertura.csv` | Coincide |
| 27 | `02` §5: Salto Vida 24→25p SCZ ciudad / Oruro / Riberalta / Warnes | `34→262 / 21→120 / 12→37 / 23→46` | `34→262 / 21→120 / 12→37 / 23→46` | `metricas_municipales_completas.csv` | Coincide |
| 28 | `02` §6.1: `BO-S` Avasallamientos 2024 `CR1` y `HHI_inf` | `CR1 = 9.8%` (`9.76`) / `HHI_inf = 761.5` | `9.76` / `761.5` | `concentracion_espacial_municipal.csv` | Coincide |

*(Nota: se verificaron además las 5 filas agrupadas de `02` §5 L155 —Sacaba `20→28`, La Paz `16→24`, Montero `12→20`, Sucre `5→13`, Bermejo `3→11`, suma `56→96`— y la comparación de `BO-L` Personas 2024 en L184 —El Alto `2,120` vs La Paz `769`—, resultando todas exactas).*

---

### 2.4 Auditoría Bibliográfica, Estructural y Verificación Externa

#### A. Observatorios comparados ([matriz_observatorios_comparados.csv](file:///workspace/obscd/reports/tables/matriz_observatorios_comparados.csv) ↔ [03_estudios_y_observatorios_comparados.md](file:///workspace/obscd/reports/03_estudios_y_observatorios_comparados.md))
- **Esquema exacto:** 12 columnas exactas según especificación (`region`, `pais_o_organismo`, `sistema_o_estudio`, `institucion`, `nivel_geografico_minimo`, `fuentes_datos`, `periodicidad`, `datos_abiertos_formato`, `estandar_taxonomico`, `cobertura_tematica`, `brecha_o_leccion_para_obscd`, `url_verificada`) en **38 registros**.
- **Completitud y URLs:** **0** celdas vacías, **0** placeholders y **38 URLs únicas** válidas sintácticamente; el **100%** (`38/38`) de las URLs del CSV aparece literalmente en `03_estudios_y_observatorios_comparados.md`.
- **Cifras del OBSCD citadas en `03`:** Verificadas directamente contra los archivos del repositorio (`556` cuadros, `56,434` observaciones totales, `56,327` Policía Boliviana en `551` cuadros, `107` UNODC en `5` cuadros, `103` conceptos delictivos en `dim_delitos.csv`).

#### B. Bibliografía académica ([bibliografia_academica_verificada.csv](file:///workspace/obscd/reports/tables/bibliografia_academica_verificada.csv) ↔ [04_revision_bibliografica_academica.md](file:///workspace/obscd/reports/04_revision_bibliografica_academica.md))
- **Esquema exacto:** 11 columnas exactas (`id_ref`, `autores`, `anio`, `titulo`, `revista_o_editorial`, `eje_tematico`, `alcance_geografico`, `metodo_principal`, `hallazgo_clave`, `relevancia_para_obscd`, `doi_o_url`) en **28 filas** (`REF-01` a `REF-28`, desglosadas en 8 del Eje 1, 5 del Eje 2, 7 del Eje 3 y 8 del Eje 4).
- **Coherencia 100% cuerpo ↔ APA 7 ↔ CSV:**
  - Las **28 referencias** del CSV están citadas en el cuerpo narrativo/tablas de `04` (Secciones 1–4) y figuran en las **28 entradas** de la lista APA 7 (Sección 5), con títulos exactos y **27/27 DOIs** (`https://doi.org/...`) idénticos carácter por carácter (más `REF-04` Brantingham & Brantingham, 1995a, capítulo impreso PERF sin DOI).
  - **0 citas huérfanas:** Ninguna cita autor-año en el texto carece de entrada en APA 7 ni en el CSV, y ninguna fila del CSV quedó sin citar.
  - **Transparencia ante `HTTP 503` en `04`:** Las dos referencias sin año impreso recuperado (`REF-10` Buil-Gil et al., `s.f.`; `REF-13` Rogers, `s.f.`) y las tres referencias con editorial indexada sin título completo de revista (`REF-16` Besag et al., 1991; `REF-17` Law et al., 2014; `REF-19` Hamed & Rao, 1998) están declaradas explícitamente en `04` §1.2 en cumplimiento estricto de la regla anti-fabricación.

#### C. Muestreo de verificación externa vía `search_web`
Se ejecutaron **8 consultas independientes** con `search_web` (5 referencias académicas + 3 observatorios):
1. `"10.1111/1745-9125.12070" Weisburd Law of Crime Concentration` (`REF-01`) → **`HTTP 503`**
2. `"10.1186/s40163-019-0100-5" Chainey Crime concentration Latin America` (`REF-02`) → **`HTTP 503`**
3. `"10.1038/s41562-021-01139-z" Nivette COVID-19 crime` (`REF-21`) → **`HTTP 503`**
4. `"10.1016/j.jdeveco.2024.103262" Sviatschi Trako women justice centers Peru` (`REF-12`) → **`HTTP 503`**
5. `"10.1016/j.ehb.2021.100991" Hoehn-Velasco great crime recovery Mexico` (`REF-23`) → **`HTTP 503`**
6. `"gob.mx/sesnsp" "datos abiertos de incidencia delictiva"` (México SESNSP) → **`HTTP 503`**
7. `"cead.minsegpublica.gob.cl" estadísticas delictuales ENUSC` (Chile CEAD/ENUSC) → **`HTTP 503`**
8. `"data.police.uk" LSOA monthly crime data Home Office` (Reino Unido `data.police.uk`) → **`HTTP 503`**

**Error de red observado:** Todas las llamadas devolvieron `transport error (Unavailable, HTTP 503): No capacity available for model gemini-3.5-flash-lite on the server: UNAVAILABLE (code 503)`. Se deja constancia explícita de que la verificación externa en vivo quedó bloqueada por indisponibilidad del proveedor de búsqueda, habiéndose completado al 100% la auditoría estructural, sintáctica de URLs/DOIs y consistencia interna.

---

### 2.5 Integridad del Repositorio Git

La ejecución de `git -C /workspace/obscd status --short` y `git -C /workspace/obscd diff --stat` confirmó que **ningún archivo previo del repositorio** (`src/`, `tests/`, `data/`, `odkn/`, `datapackage.json`, `llms.txt`, `README.md`, `pyproject.toml`, `uv.lock`) fue modificado ni borrado. El estado de trabajo registra únicamente los dos directorios nuevos creados por el enjambre:

```text
?? analysis/
?? reports/
```

---

## 3. Hallazgos Menores y Recomendaciones (No Bloqueantes)

Ninguno de los siguientes tres puntos altera cifras de los CSV ni invalida el análisis, pero se recomiendan para pulitura editorial y futuras rondas cuando se restablezca `search_web`:

1. **Conteo en prosa de series que pasan a significancia ($p < 0.05$) en `01` §4.2 (línea 95):** El encabezado dice **`(11 series)`**, pero el cálculo exacto de Mann-Kendall (y la enumeración nominal incluida dentro del mismo párrafo!) corresponde a **14 series** que pasan de $p \ge 0.05$ (`2019–2024`) a $p < 0.05$ (`2019–2025p`): `BO-B` (Propiedad, Avasallamientos), `BO-C` (Libertad, Personas, Propiedad), `BO-H` (Libertad), `BO-L` (ACS), `BO-O` (Libertad Sexual), `BO-P` (Libertad Sexual, Armas), `BO-S` (Violencia Familiar, Personas) y `BO-T` (Trata, Avasallamientos), además de `BO-H` ACS que pierde significancia y 10 series no significativas que invierten signo (total = `25` cambios de categoría reportados correctamente en línea 93). **Recomendación:** actualizar `(11 series)` a `(14 series)` en una eventual revisión editorial de `01_metricas_departamentales.md`.
2. **Fila agregada en descomposición de la anomalía 2025p en `02` §5 (línea 150):** Aunque los rankings de ciudades capitales (§3) y municipios no capitales (§4) excluyen estrictamente `Resto de municipios`, la tabla de descomposición territorial del salto 2025(p) en *Delitos contra la vida* (§5) incluye a `Resto de municipios (BO-S)` (`28 → 43`, `+15`), etiquetado explícitamente como `Tipo = Agregado`. **Recomendación:** mantener o separar en nota al pie de esa tabla para dejar aún más nítida la distinción entre unidades nominales y el agregado residual cruceño.
3. **Matiz documental de conteos de notas al pie en `04` §2.2 (línea 50):** Se menciona *"545 cuadros del E-Dossier marcan la gestión 2025 como preliminar (`preliminar = TRUE`)"* y *"43 cuadros"* en trata. Dichos conteos (`545` y `43`) provienen exactamente de las frecuencias de notas al pie de la Policía Boliviana en [metodologia_fuentes.md](file:///workspace/obscd/odkn/references/metodologia_fuentes.md), mientras en [dim_cuadros.csv](file:///workspace/obscd/data/processed/dimensiones/dim_cuadros.csv) la columna `tiene_preliminar == True` suma `547` cuadros (2 cuadros tienen columna 2025p sin la nota al pie textual) y las notas con *"personas desaparecidas"* suman `44` al incluir el cuadro `1.1.5` de UNODC. **Recomendación:** precisar esa distinción si se actualiza `04`, y completar los metadatos bibliográficos pendientes (`s.f.` en `REF-10`/`REF-13` y nombres de revista completos en `REF-16`/`REF-17`/`REF-19`) más el muestreo externo en línea una vez que `search_web` recupere capacidad.
