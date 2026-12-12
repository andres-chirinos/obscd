# Informe Integrado: Métricas Departamentales/Municipales (OBSCD 2019–2025p) y Revisión Bibliográfica Comparada

**Proyecto:** [obscd](file:///workspace/obscd/README.md) — E-Dossier de Seguridad Ciudadana de Bolivia (`556` cuadros, `56,434` observaciones normalizadas, `2019–2025p`).  
**Dictamen de auditoría independiente:** **APROBADO** — verificado determinísticamente y sin modificación de archivos fuente previos ([05_auditoria_calidad.md](file:///workspace/obscd/reports/05_auditoria_calidad.md)).

---

## Índice de Entregables Reproducibles

| Componente | Descripción | Ruta |
| :--- | :--- | :--- |
| **Análisis departamental** | Informe completo: series, LQ, anomalía 2025p, capacidad policial 2024 y UNODC | [01_metricas_departamentales.md](file:///workspace/obscd/reports/01_metricas_departamentales.md) |
| **Análisis municipal** | Informe completo: 9 capitales + El Alto, 95 municipios nominales, `Resto` y HHI/CR1 | [02_metricas_municipales.md](file:///workspace/obscd/reports/02_metricas_municipales.md) |
| **Observatorios comparados** | 38 sistemas/estudios subnacionales e internacionales + hoja de ruta OBSCD | [03_estudios_y_observatorios_comparados.md](file:///workspace/obscd/reports/03_estudios_y_observatorios_comparados.md) |
| **Revisión académica** | 28 referencias verificadas (27 DOIs + 1 capítulo PERF) en 5 ejes y agenda OBSCD | [04_revision_bibliografica_academica.md](file:///workspace/obscd/reports/04_revision_bibliografica_academica.md) |
| **Auditoría de calidad** | Re-ejecución, reconciliación independiente, 45 cotejos MD↔CSV, citas y Git | [05_auditoria_calidad.md](file:///workspace/obscd/reports/05_auditoria_calidad.md) |
| **Scripts reproducibles** | Cálculos en Python 3 estándar (salida `0`, `assert` de reconciliación) | [compute_dept_metrics.py](file:///workspace/obscd/analysis/compute_dept_metrics.py) · [compute_muni_metrics.py](file:///workspace/obscd/analysis/compute_muni_metrics.py) |
| **Tablas CSV (9 archivos)** | Métricas departamentales, policiales, anomalías, capitales, municipios, HHI, matriz y biblio | [`reports/tables/`](file:///workspace/obscd/reports/tables) |

---

## 1. Síntesis Ejecutiva: Tendencias Territoriales 2019–2025(p)

Entre **2019 y 2025(p)**, el E-Dossier del OBSCD registra **515,561 denuncias acumuladas** de delitos de **Alta Connotación Social (ACS)** en Bolivia (serie armonizada). En la ventana definitiva **2019–2024**, el total nacional creció **+6.50%** (`74,532 → 79,380`; CAGR `+1.27%`), impulsado por el rebote posterior al valle pandémico de **2020** (`57,687`). Al incorporar **2025(p)** (`76,999` armonizado; `-3.00%` YoY frente a 2024), la variación acumulada desde 2019 se modera a **+3.31%** (**+33.48%** respecto a 2020), con una tasa nacional de **647.40** (2019) → **666.14** (2024) → **644.60** (2025p) denuncias por 100,000 habitantes.

### 1.1 Panorama por departamento (`2.1.2` / `sum9`, `13.1.1.2`, `13.4`–`13.7`)

| Departamento | ACS 2019 | ACS 2024 | ACS 2025(p) | Share 19 → 25p ($\Delta$ pp) | Var. 19–24 | Var. 19–25p | YoY 24–25p | MK $p$ (19–25p) | Tasa 100k (24 → 25p) | Quiebre Pob. 23→24 | Carga 2024 (Den./Pol.) |
| :--- | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: | :---: | ---: | ---: |
| **Santa Cruz (`BO-S`)** | 30,090 | 28,546 | 28,112 | 40.37% → 36.51% (-3.86) | -5.13% | -6.57% | -1.52% | 0.764 | 863.12 → 844.61 | -5.14% | **5.80** |
| **La Paz (`BO-L`)** | 13,252 | 17,450 | 17,179 | 17.78% → 22.31% (**+4.53**) | +31.68% | +29.63% | -1.55% | **0.036** | 559.21 → 550.23 | +1.31% | 1.48 |
| **Cochabamba (`BO-C`)** | 9,890 | 12,536 | 12,478 | 13.27% → 16.21% (**+2.94**) | +26.75% | +26.17% | -0.46% | 0.072 | 588.51 → 584.00 | -0.79% | 2.48 |
| **Tarija (`BO-T`)** | 5,807 | 6,229 | 5,139 | 7.79% → 6.67% (-1.12) | +7.27% | -11.50% | -17.50% | 0.368 | **1,110.79 → 921.05** | **-8.15%** | 3.34 |
| **Chuquisaca (`BO-H`)** | 3,338 | 4,831 | 4,208 | 4.48% → 5.47% (+0.99) | +44.73% | +26.06% | -12.90% | 0.072 | 764.68 → 670.23 | -5.47% | 3.31 |
| **Potosí (`BO-P`)** | 4,798 | 3,980 | 3,784 | 6.44% → 4.91% (-1.52) | -17.05% | -21.13% | -4.92% | 0.548 | 446.28 → 424.64 | -3.56% | 2.40 |
| **Beni (`BO-B`)** | 3,930 | 3,026 | 3,158 | 5.27% → 4.10% (-1.17) | -23.00% | -19.64% | +4.36% | 0.230 | 563.81 → 584.63 | +2.09% | 2.41 |
| **Oruro (`BO-O`)** | 1,669 | 1,462 | 1,636 | 2.24% → 2.12% (-0.11) | -12.40% | -1.98% | **+11.90%** | 0.764 | 246.83 → 275.63 | **+6.24%** | **0.58** |
| **Pando (`BO-N`)** | 1,758 | 1,320 | 1,305 | 2.36% → 1.69% (-0.66) | -24.91% | -25.77% | -1.14% | 0.764 | **909.46 → 885.28** | **-14.00%** | 1.44 |
| **Bolivia (`BO`)** | **74,532** | **79,380** | **76,999** | **100.00%** | **+6.50%** | **+3.31%** | **-3.00%** | **0.230** | **666.14 → 644.60** | **-2.08%** | **2.52** |

Fuentes: [metricas_departamentales_resumen.csv](file:///workspace/obscd/reports/tables/metricas_departamentales_resumen.csv) y [capacidad_policial_departamental_2024.csv](file:///workspace/obscd/reports/tables/capacidad_policial_departamental_2024.csv).

- **Desplazamiento del peso hacia La Paz y Cochabamba:** Aunque el eje troncal concentra el **75.03%** de las denuncias nacionales en 2025(p), **La Paz** ganó **+4.53 pp** (tendencia creciente significativa, $\tau = 0.7143, p = 0.0355$) y **Cochabamba** **+2.94 pp**, mientras **Santa Cruz** retrocedió **-3.86 pp**. Las tasas per cápita más elevadas corresponden a **Tarija (921.05)**, **Pando (885.28)** y **Santa Cruz (844.61)** por 100k hab., pero la carga operativa policial recae de manera desproporcionada sobre **Santa Cruz** (**5.80** denuncias/policía y **139.93**/infraestructura frente a **0.58** y **12.71** en **Oruro**; **31,468** efectivos y **1,106** infraestructuras a nivel nacional).
- **Especialización delictiva (*Location Quotients*, LQ):** **Oruro** exhibe el perfil relativo más severo del país pese a su menor tasa global (LQ 2025p en **Vida = 6.25**, **Feminicidio = 3.40**, **Trata = 2.65**, **Libertad sexual = 1.79**); **Beni** y **Pando** destacan en **Armas de fuego** (`3.18` y `2.28`) y **Propiedad** (`1.61` y `1.63`); **La Paz** en **Avasallamientos** (`2.43`) y **Trata** (`1.71`); **Chuquisaca** en **Libertad** (`2.68`); y **Cochabamba** en **Personas/lesiones** (`1.36`).
- **Tendencias por delito:** A escala nacional (2019–2025p), muestran caídas significativas **Avasallamientos** (`-69.58%`, $p = 0.0069$) y **Feminicidio** (`-28.45%`, $p = 0.0163$), y alza significativa **Trata y tráfico** (`+62.36%`, $p = 0.0355$, aunque con caída `-32.38%` YoY en 2025p). **Violencia familiar** sigue siendo el primer grupo (`41.20%` del ACS en 2025p, `>92%` víctimas mujeres), pero cayó `-10.98%` respecto a 2019 (con descenso significativo en Santa Cruz, $p = 0.0355$), mientras **Propiedad** (`29.14%`), **Personas** (`14.46%`) y **Libertad sexual** (`11.91%`, con **56.67%–58.97%** de víctimas mujeres de 0–17 años) sostienen el rebote post-COVID.

### 1.2 Panorama municipal: 9 capitales + El Alto y municipios no capitales

1. **Concentración en 10 urbes principales (`2.1.3` / `sum9_cap`):** Las 9 capitales más El Alto concentran el **68.11%** de las denuncias nacionales en 2024 (`54,063`) y el **67.88%** en 2025p (`52,268` armonizado; `-3.32%` YoY; `+31.38%` sobre 2020). Muestran expansión estadísticamente significativa (2019–2025p) **La Paz** (`+26.13%`, Theil-Sen `+537.67`/año, $p = 0.0227$) y **Cochabamba** (`+34.63%`, `+367.60`/año, $p = 0.0163$), junto a fuerte crecimiento en **El Alto** (`+48.94%` en 2019–2024, $p = 0.0715$ en 7 años), frente a la caída significativa de **Trinidad** (`-35.56%`, `-47.00`/año, $p = 0.0355$). En densidad territorial, **Cochabamba** (`2,319.58`/100 km² en 2024) y **El Alto** (`2,053.93`/100 km²) duplican con creces a Santa Cruz de la Sierra (`1,364.60`).
2. **Focos metropolitanos, fronterizos y productivos fuera de capitales (`*.2.<depto>.1.1`):** Entre los **95 municipios nominales no capitales** (sumas parciales sobre `apartados_reportados_de_9`, sin mezclar `Resto de municipios`), destacan coronas metropolitanas como **Warnes** (`1,882 → 1,995`, `8/9`), **Sacaba** (`1,552 → 1,661`, `+46.28%` 19–24, `8/9`), **Quillacollo** (`1,317 → 1,288`, `8/9`), **La Guardia** (`1,113 → 1,063`, `6/9`), **Cotoca** (`854 → 853`, `6/9`) y **Viacha** (`322 → 556` en 2024, `+72.67%`, bajando a `435` en 2025p, `8/9`); polos agroindustriales/amazónicos como **Montero** (`1,581 → 1,798`, `8/9`) y **Riberalta** (`723 → 1,021`, `+41.22%` YoY, `9/9`); y nodos fronterizos como **Yacuiba** (`1,405 → 950`, `+71.55%` 19–24, `9/9`), **Bermejo** (`412 → 436`, `9/9`), **Guayaramerín** (`311 → 274`, `8/9`) y **Puerto Quijarro** (`290 → 304`, `3/9`). En contraste, enclaves mineros como **Llallagua** (`-36.30%` 19–24) y **Huanuni** (`-57.89%`) disminuyeron sus registros.
3. **Regímenes de concentración espacial (`CR1` y `HHI`):** Pando (`CR1` medio `96.6%`, `HHI_inf = 9,365.7`), Chuquisaca (`82.6%`) y Oruro (`80.5%`) muestran monocentrismo extremo; La Paz presenta bicefalia (`La Paz + El Alto = 75%–96%`); mientras Santa Cruz (`CR1 = 50.0%`; Avasallamientos `9.8%`, `HHI_inf = 761.5`), Cochabamba (`50.0%`) y Beni (`42.0%`, con Riberalta superando a Trinidad en Vida y Avasallamientos) muestran policentrismo metropolitano y territorial. Ver [metricas_capitales_y_el_alto.csv](file:///workspace/obscd/reports/tables/metricas_capitales_y_el_alto.csv), [metricas_municipales_completas.csv](file:///workspace/obscd/reports/tables/metricas_municipales_completas.csv), [resumen_municipios_cobertura.csv](file:///workspace/obscd/reports/tables/resumen_municipios_cobertura.csv) y [concentracion_espacial_municipal.csv](file:///workspace/obscd/reports/tables/concentracion_espacial_municipal.csv).

---

## 2. Alertas Metodológicas Críticas para Interpretar el E-Dossier

| Alerta | Evidencia empírica en el dataset | Regla aplicada en este estudio |
| :--- | :--- | :--- |
| **1. Carácter preliminar `2025(p)` y desfase `*_0.xlsx`** | `2.1.1`/`2.1.2` suman `77,063` y `2.1.3` suma `52,301`, frente a `sum9 = 76,999` y `52,268` por la revisión `*_0.xlsx` del Apartado 05 (`-64` nacional / `-33` capitales), ya incorporada en `13.1.1.*_0.xlsx`. Además, `13.3.1.1` intercambia Vida y Trata, `13.2.*` divide siempre por `365` y el día *Indeterminado* colapsa de `7,595` (2024) a `2` (2025p). | Reconciliación exacta `diff == 0` en **2019–2024**; en **2025(p)** armonización a `sum9` (**Opción A**) y reporte en doble ventana (`2019–2024` definitivo vs `2019–2025p`). |
| **2. Anomalía `2025(p)` en Delitos contra la Vida (`+112.80%`)** | Salto de `453 → 964` (`+511`), explicado en **91.98%** por *Homicidio* (`269 → 739`). El `77.9%` del alza está en 10 ciudades, lideradas por **Santa Cruz de la Sierra** (`34 → 262`) y **Oruro** (`21 → 120`), con meseta Ene–Ago (`89.82%` del salto nacional) y retorno al nivel base en Nov–Dic, más alza de sexo indeterminado (`23 → 105`). | Señal compatible con reclasificación o registro preliminar pendiente de depuración; no interpretar como ola letal consolidada sin cifras definitivas y cruce forense/fiscal. |
| **3. Quiebre poblacional INE REV 2025 vs Censo 2024** | Cambio de INE REV 2020 (2019–2023) a INE REV 2025 (2024–2025p) redujo la población implícita nacional `-2.08%` (Pando `-14.00%`, Tarija `-8.15%`, 10 ciudades `-16.17%`, Cobija `-35.44%`), inflando mecánicamente tasas (Cobija `2,136.32/100k` en 2024). Además, `13.4.1.1`/`13.6.1.1` usan Censo 2024 preliminar (`11,312,620`) vs `11,916,453` en `13.1.1.2`. | Tasas policiales recalculadas sobre base homogénea INE REV 2025 usando conteos exactos desde superficie (`31,468` efectivos; `1,106` infraestructuras); advertencia sobre saltos `2023→2024`. |
| **4. Cobertura municipal parcial y vacío `BO-H` Ap. 09** | De `114` entradas en `dim_territorios.csv`, solo `10` tienen total exacto ACS; `95` tienen entre `1` y `9` apartados (resto en `9` `Resto de municipios`). Chuquisaca (`BO-H`) carece de `9.2.1.1.1`. | Exclusión de `Resto` en rankings nominales; `BO-H` Propiedad marcado como `NA` (nunca `0`) fuera de Sucre (`9.1.1.3`); tasa derivada solo en las 10 ciudades donde falta `13.1.*`. |

---

## 3. Síntesis de la Revisión Bibliográfica Comparada (Institucional y Académica)

### 3.1 Posicionamiento del OBSCD frente a 38 observatorios y referentes internacionales

El análisis comparado ([03_estudios_y_observatorios_comparados.md](file:///workspace/obscd/reports/03_estudios_y_observatorios_comparados.md) y [matriz_observatorios_comparados.csv](file:///workspace/obscd/reports/tables/matriz_observatorios_comparados.csv)) muestra que mientras el OBSCD se mantiene en un esquema de **cuadros Excel anuales agregados** sobre fuente policial casi única (`99.8%`), los referentes regionales y globales ya operan con estándares superiores en cuatro dimensiones:
1. **Desagregación municipal completa y microdatos periódicos:** **México (SESNSP)** publica mensualmente la totalidad de sus municipios separando carpetas de investigación y víctimas; **Chile (CEAD)** cubre todas las comunas trimestralmente (distinguiendo denuncias y detenciones); **Uruguay (AECA/SGSP)** libera trimestralmente microdatos abiertos desde 2013 (`CSV/XLSX/XML/JSON`); **Perú (*DataCrim* / SIDPOL)** georreferencia denuncias distritales y por comisarías; y **Reino Unido (`data.police.uk`)** y **EE.UU. (FBI NIBRS/CDE)** liberan eventos por LSOA/agencia vía API.
2. **Validación automatizada y taxonomía internacional (ICCS):** **Brasil (SINESP VDE)** impone un validador mensual federal el día 15 que impediría desfases como `*_0.xlsx` o filas intercambiadas (`13.3.1.1`), y **UNODC (ICCS 2015)** / **Eurostat (`crim_*`)** mapean por conducta observable (separando personas desaparecidas de trata, como ya hace **Perú ONSC**, y tentativas de consumados como **Argentina SNIC** y **CEPAL OIG**).
3. **Triangulación forense, fiscal y de salud (CIE-10):** **Colombia (*Forensis* INMLCF)**, **Brasil (*Atlas da Violência* / SIM)** y **México (INEGI EDR)** contrastan denuncias policiales con necropsias y certificados CIE-10 (estimando incluso *"homicidios ocultos"* en causas indeterminadas), capacidad ausente en Bolivia entre OBSCD, IDIF y el **Ecosistema JL1** de la Fiscalía General (y expuesta por el embudo procesal ~`5.7%` de sentencias bajo Ley 348 documentado por la **Defensoría del Pueblo**).
4. **Encuestas periódicas de victimización y *Small Area Estimation* (SAE):** **DANE ECSC** (Colombia), **INEGI ENVIPE** (México), **ENUSC** (Chile, `>130` comunas con SAE), **NCVS** (EE.UU.) y **CSEW** (Reino Unido) miden anualmente la cifra negra, contrastando con el rezago en Bolivia desde la **EPCVcM 2016–2017** del INE.

### 3.2 Aportes clave de las 28 referencias académicas verificadas

La revisión *peer-reviewed* ([04_revision_bibliografica_academica.md](file:///workspace/obscd/reports/04_revision_bibliografica_academica.md) y [bibliografia_academica_verificada.csv](file:///workspace/obscd/reports/tables/bibliografia_academica_verificada.csv), 27 DOIs + 1 capítulo PERF; contingencia `HTTP 503` del servicio de búsqueda documentada) fundamenta directamente la interpretación de las tendencias bolivianas:
- **Escala espacial, LQ y autocorrelación:** La concentración extrema en micro-lugares en América Latina (`50%` en `3%–7.5%` de segmentos viales; Weisburd, 2015; Chainey et al., 2019; Jaitman & Ajzenman, 2016) implica que los agregados municipales del OBSCD ocultan focos intraurbanos; los **LQ** (Brantingham & Brantingham, 1995a/b) revelan especialización funcional, pero requieren cautela sin población ambiental (Andresen, 2007), mientras **LISA** (Anselin, 1995) y estudios municipales sudamericanos (Ingram & Marchesini da Costa, 2017) muestran dependencia espacial inter-jurisdiccional.
- **Cifra negra y "paradoja de la denuncia":** Las tasas administrativas reflejan capacidad institucional y confianza de reporte (Soares, 2004); la expansión de oficinas especializadas eleva las denuncias de violencia de género sin implicar necesariamente mayor violencia real (Perova & Reynolds, 2017; Sviatschi & Trako, 2024; Rogers, s.f. sobre Ley 348 en Bolivia), haciendo clave la triangulación **SAE** (Buil-Gil et al., s.f.).
- **Áreas pequeñas y series cortas:** En municipios poco poblados (Pando, Beni, rurales), las tasas crudas son volátiles y requieren suavizamiento **Empirical Bayes** (Marshall, 1991), **EBI** (Assunção & Reis, 1999) y modelos bayesianos **BYM espacio-temporales** (Besag et al., 1991; Law et al., 2014). En series de `6–7` años, **Theil-Sen** (Sen, 1968) resiste atípicos pandémicos, pero **Mann-Kendall** es sensible a autocorrelación y extremos preliminares (Hamed & Rao, 1998), y se sugiere descomposición *Shift-Share* espacial (Nazara & Hewings, 2004).
- **COVID-19 y capacidad policial:** Los descensos de 2020 y rebotes patrimoniales siguen cambios en actividades rutinarias (Nivette et al., 2021; Estévez-Soto, 2021), mientras en violencia contra la mujer coexistió contracción presencial en cuarentena y rebote en "V" (Perez-Vincent & Carreras, 2022; Hoehn-Velasco et al., 2021). Asimismo, la ausencia de correlación transversal entre dotación policial 2024 y tasa ACS ($r = 0.1083$) obedece al sesgo clásico de **simultaneidad y error de medición** (Levitt, 1997; Di Tella & Schargrodsky, 2004; Klick & Tabarrok, 2005; Chalfin & McCrary, 2018).

---

## 4. Prioridades Inmediatas Recomendadas para el OBSCD

1. **Publicar en formato abierto validado (ODKN/CSV/Parquet)** con reglas automáticas pre-publicación que bloqueen brechas `*_0.xlsx`, filas intercambiadas (`13.3.1.1`) y discrepancias de población (`11.92M` vs `11.31M`).
2. **Retroproyectar denominadores homogéneos post-Censo 2024** (2019–2025) a escala departamental y municipal para recalcular tasas sin quiebres artificiales.
3. **Eliminar `Resto de municipios` y completar `BO-H` Propiedad**, pasando a cobertura nominal de todos los municipios con cadencia trimestral y auditoría automática del salto `2025(p)` en *Homicidio*.
4. **Adoptar puente taxonómico ICCS** (separando personas desaparecidas de trata y tentativas de consumados) e instaurar interoperabilidad abierta entre **OBSCD – FGE (JL1) – IDIF/Salud (CIE-10) – INE (nueva encuesta de victimización con SAE)**.
