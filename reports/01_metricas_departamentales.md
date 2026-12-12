# Análisis de Métricas Departamentales de Seguridad Ciudadana — OBSCD E-Dossier (2019–2025p)

**Alcance:** Nivel nacional (`BO`), 9 departamentos (`BO-B` a `BO-T`), 11 series delictivas (Alta Connotación Social, apartados 03–11 y Feminicidio), capacidad policial 2024 y comparativo internacional UNODC ALC.  
**Fuentes primarias:** [`data/processed/obscd_dossier.csv`](../data/processed/obscd_dossier.csv), [`data/processed/dimensiones/dim_cuadros.csv`](../data/processed/dimensiones/dim_cuadros.csv), [`data/processed/dimensiones/dim_territorios.csv`](../data/processed/dimensiones/dim_territorios.csv), [`odkn/references/metodologia_fuentes.md`](../odkn/references/metodologia_fuentes.md).  
**Script reproducible:** [`analysis/compute_dept_metrics.py`](../analysis/compute_dept_metrics.py) (Python 3 estándar, salida verificada con código `0`).  
**Tablas generadas:**
- [`reports/tables/metricas_departamentales_resumen.csv`](tables/metricas_departamentales_resumen.csv) (110 filas × 37 columnas)
- [`reports/tables/capacidad_policial_departamental_2024.csv`](tables/capacidad_policial_departamental_2024.csv) (10 filas × 26 columnas)
- [`reports/tables/anomalias_y_perfiles_departamentales.csv`](tables/anomalias_y_perfiles_departamentales.csv) (712 filas × 11 columnas)

---

## 1. Resumen Ejecutivo

Entre **2019 y 2025(p)**, el sistema OBSCD registró un acumulado de **515,561 denuncias de delitos de Alta Connotación Social (ACS)** en Bolivia (serie armonizada). En la ventana definitiva **2019–2024**, las denuncias nacionales crecieron **+6.50%** (de **74,532** a **79,380**; CAGR **+1.27%** anual), impulsadas por el rebote post-COVID (**2020 = 57,687**). Al incorporar **2025(p)** (preliminar, **76,999** denuncias armonizadas), el volumen nacional retrocede **-3.00% YoY** respecto a 2024, moderando la variación acumulada 2019–2025(p) a **+3.31%** (tasa oficial de **647.40** en 2019 a **666.14** en 2024 y **644.60** por 100,000 hab. en 2025p).

Cinco hallazgos estructuran el panorama departamental y metodológico:

1. **Reconfiguración territorial hacia el eje occidental–central:** Entre 2019 y 2025(p), **La Paz** ganó **+4.53 puntos porcentuales** de participación nacional (de 17.78% a 22.31%, con tendencia Mann-Kendall creciente significativa `tau = 0.7143, p = 0.0355`) y **Cochabamba** ganó **+2.94 pp** (de 13.27% a 16.21%), mientras **Santa Cruz** perdió **-3.86 pp** (de 40.37% a 36.51%) y **Potosí** **-1.52 pp** (de 6.44% a 4.91%). No obstante, las tasas per cápita más altas en 2025(p) persisten en **Tarija (921.05)**, **Pando (885.28)** y **Santa Cruz (844.61)** por 100,000 hab., frente a **Oruro (275.63)**.
2. **Cambio de composición delictiva:** **Violencia Familiar (apartado 03)** sigue siendo el primer componente (41.20% del ACS en 2025p), pero perdió **-6.61 pp** desde 2019 (47.81%), cayendo significativamente en Santa Cruz (`tau = -0.7143, p = 0.0355`). En sentido opuesto ganaron peso **Delitos contra las Personas (+3.12 pp)** y **Delitos contra la Libertad Sexual (+2.97 pp)**. **Avasallamientos (-69.58%, `tau = -0.9048, p = 0.0069`)** y **Feminicidio (-28.45%, `tau = -0.8095, p = 0.0163`)** exhiben las reducciones nacionales estadísticamente más robustas.
3. **Anomalía crítica de 2025(p) en Delitos contra la Vida (+112.80% YoY):** Las denuncias pasaron de **453** (2024) a **964** (2025p). El **91.98%** del incremento (+470 de +511 casos) corresponde a **Homicidio** (269 → 739, +174.72%), y el **86.30%** se concentró en cuatro departamentos: **Santa Cruz** (136 → 435; +299), **Oruro** (30 → 128; +98), **Beni** (33 → 65; +32) y **Pando** (12 → 24; +12). La desagregación mensual muestra que el **89.82%** del salto nacional (+459 casos) ocurrió en **Enero–Agosto 2025(p)** (+167.52% vs 2024) y se atenuó hacia fin de año (**Santa Cruz** volvió en diciembre a 9 casos, igual que dic-2024; **Oruro** bajó a 1 en noviembre y 0 en diciembre), acompañado de un salto de víctimas con sexo indeterminado (23 → 105), lo que sugiere un posible efecto de reclasificación o registro preliminar en 2025(p).
4. **Quiebre poblacional INE REV 2025 y brecha de denominadores en capacidad policial:** La adopción de las proyecciones INE REV 2025 en 2024 redujo la población implícita nacional en **-2.08%** (de 12,169,501 en 2023 a 11,916,453 en 2024), con caídas fuertes en **Pando (-14.00%)**, **Tarija (-8.15%)**, **Chuquisaca (-5.47%)** y **Santa Cruz (-5.14%)**, y alzas en **Oruro (+6.24%)**, **Beni (+2.09%)** y **La Paz (+1.31%)**. A ello se suma un hallazgo forense clave: los cuadros policiales `13.4.1.1` y `13.6.1.1` (2024) emplearon el conteo censal preliminar (**11,312,620 hab.**) en lugar de INE REV 2025 (**11,916,453 hab.**). Recuperando los conteos exactos desde las tasas por área (`13.5.1.1` y `13.7.1.1`), Bolivia cuenta con **31,468 efectivos** y **1,106 infraestructuras policiales**, con una sobrecarga extrema en **Santa Cruz (5.80 denuncias ACS por policía y 139.93 por infraestructura)** frente a **Oruro (0.58 y 12.71)**.
5. **Contraste internacional (UNODC ALC):** Bolivia mantiene una de las tasas de homicidio intencional más bajas de América Latina y el Caribe en 2024 (**3.65 por 100,000 hab.**, puesto **28/29**, muy por debajo de la mediana regional de **18.13**), pero ocupa una posición intermedia en violencia sexual (**81.44 por 100,000 hab.**, puesto **9/19**, sobre la mediana de **73.58**) y encabeza en valores absolutos el cuadro UNODC de trata de personas 2023 (**708 casos, puesto 1/11**), debido a la nota metodológica que incluye denuncias de personas desaparecidas.

---

## 2. Metodología, Reglas Anti-Doble-Conteo y Auditoría de Consistencia

### 2.1 Reglas base y verificaciones implementadas
- **Anti-doble-conteo:** Toda agregación filtra `es_total == 'False'`, `unidad_id == 'numero'` para conteos absolutos y separa estrictamente `sujeto_estadistico` (`hecho_denunciado`, `victima`, `sindicado`, `servidor_policial`, `infraestructura_policial`), verificando unicidad por `(cuadro, anio, categoria_concepto_id)`.
- **Ventanas temporales:** Dado que 2025(p) es preliminar (aunque contiene los 12 meses completos), todas las variaciones y CAGR se reportan en doble ventana: **2019–2024 (definitivo)** y **2019–2025(p) (serie completa)**, más YoY **2024→2025(p)** y rebote post-COVID **2020→2025(p)**.
- **Tasas oficiales vs derivadas:** El Apartado 13 provee `tasa_100k_hab` oficial para ACS (`13.1.1.2`), Violencia Familiar (`13.1.2.1`), Vida (`13.1.3.1`), Feminicidio (`13.1.3.5.1`), Libertad Sexual (`13.1.4.1`), Trata (`13.1.5.1`), Libertad (`13.1.6.1`) y Personas (`13.1.7.1`). Para **Propiedad (09)**, **Armas (10)** y **Avasallamientos (11)** —que carecen de cuadro departamental en `13.1.*`— se derivaron tasas usando la población implícita de `2.1.2_armonizado / 13.1.1.2 * 100,000`, etiquetadas como `derivada_pob_implicita` (a nivel nacional `BO`, estas tasas coinciden exactamente con el cuadro `13.1.1.1`).
- **Tendencias no paramétricas:** Se implementaron **Theil-Sen** (mediana de las 21 pendientes por pares sobre 2019–2025p) y **Mann-Kendall** bilateral con corrección por empates en varianza (`Var(S)`) y corrección de continuidad (`|S|-1`), evaluando sensibilidad frente a la ventana definitiva **2019–2024** (`n = 6`, 15 pares).

### 2.2 Hallazgos forenses de consistencia en los archivos fuente del E-Dossier
La auditoría automatizada mediante `assert` en [`compute_dept_metrics.py`](../analysis/compute_dept_metrics.py) comprobó **reconciliación exacta (`diff == 0`) en 2019–2024** entre los 9 apartados (`3.1.1.1`–`11.1.1.1`), `2.1.2` y `2.1.1`, y descubrió cuatro particularidades metodológicas críticas en la fuente oficial:

1. **Revisión parcial `*_0.xlsx` en 2025(p) (-64 casos en Apartado 05):** En 2025(p), la suma de los 9 apartados (`sum9 = 76,999`) difiere en exactamente **-64 casos** respecto al cuadro `2.1.2` (`77,063`) y `2.1.1` (`77,063`). El origen es el archivo revisado `5.1.1.1 ..._0.xlsx` (**9,174** casos frente a **9,238** en `2.1.1` y en el numerador implícito de `13.3.4.1`), con diferencias exactas en **Santa Cruz (-38)**, **La Paz (-13)**, **Cochabamba (-5)**, **Oruro (-4)**, **Potosí (-2)** y **Tarija (-2)** (`0` en Beni, Chuquisaca y Pando). Además, las tasas oficiales `13.1.1.1_0.xlsx` y `13.1.1.2_0.xlsx` en 2025(p) ya utilizan `sum9 = 76,999` como numerador (verificado frente a `3.1.1.1/13.1.2.1` y `8.1.1.1/13.1.7.1`, que arrojan idéntica población nacional de **11,945,263 hab.**). Siguiendo la regla de armonización (Opción A), las tablas usan **`sum9` (`76,999`)** para `v2025p` de ACS, shares, LQ, población implícita 2025 y consistencia de promedio diario/densidad, dejando registro explícito de la brecha en el bloque `reconciliacion_2025p_rev0` de [`anomalias_y_perfiles_departamentales.csv`](tables/anomalias_y_perfiles_departamentales.csv) (mientras `13.2.1.2`, `13.3.1.2` y `13.3.4.1` en el dossier crudo conservan los totales previos sin revisar: `211.132/día`, `7.0148/100km2` y `0.8409/100km2`).
2. **Denominador femenino en `13.1.3.5.1` (Feminicidio):** A diferencia de los demás cuadros departamentales de `13.1.*`, `13.1.3.5.1` divide las denuncias de feminicidio entre la **población proyectada de mujeres** (~50% de la población total, coherente con la nota del cuadro `13.1.3.2`), por lo que la tasa nacional de 2024 (**1.41 por 100k mujeres**) no es directamente comparable sobre población total (`84 / 11,916,453 * 100k = 0.70`).
3. **Intercambio de filas en `13.3.1.1` (nacional por grupo):** El cuadro `13.3.1.1` intercambia los valores de *Delitos contra la vida* y *Trata de personas* en 2024 (`0.1150` vs `0.0412` por 100 km²) y 2025p (`0.0777` vs `0.0877`). Este error no afecta a los cuadros específicos `13.3.3.1` (Vida) ni `13.3.5.1` (Trata), utilizados en nuestras tablas.
4. **Divisor fijo de 365 días en `13.2.*`:** Todos los promedios diarios oficiales en `13.2.*` dividen entre `365.0` incluso en años bisiestos (2020 y 2024).

---

## 3. Panorama Nacional por Apartado (2019–2025p)

La siguiente tabla resume las 11 series nacionales (`BO`) contenidas en [`metricas_departamentales_resumen.csv`](tables/metricas_departamentales_resumen.csv):

| Serie | 2019 | 2020 | 2024 | 2025(p) | Acum. 19–25p | Var. 19–24 | Var. 19–25p | YoY 24–25p | Rebote 20–25p | Theil-Sen | MK $\tau$ ($p$) | Tasa 100k 2024 → 2025p (Fuente) | Prom. diario 2025p | Densidad 2025p |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- | ---: | :--- |
| **Alta Connotación Social (ACS)** | 74,532 | 57,687 | 79,380 | 76,999 | 515,561 | +6.50% | +3.31% | -3.00% | +33.48% | +1,495.0 | 0.429 (0.230) | 666.14 → 644.60 (`oficial`) | 210.96 | 7.0090 / 100 km² |
| 03 Violencia Familiar | 35,634 | 29,802 | 34,024 | 31,723 | 237,766 | -4.52% | -10.98% | -6.76% | +6.45% | -322.0 | -0.143 (0.764) | 285.52 → 265.57 (`oficial`) | 86.91 | 2.8876 / 100 km² |
| 04 Delitos contra la vida | 497 | 428 | 453 | 964 | 3,786 | -8.85% | +93.96% | +112.80% | +125.23% | +28.5 | 0.333 (0.368) | 3.80 → 8.07 (`oficial`) | 2.64 | 0.8775 / 1,000 km² |
| 05 Libertad sexual | 6,666 | 5,599 | 9,705 | 9,174 | 56,995 | +45.59% | +37.62% | -5.47% | +63.85% | +715.0 | 0.619 (0.072) | 81.44 → 76.80 (`oficial`) | 25.13 | 0.8351 / 100 km² |
| 06 Trata y tráfico de personas | 526 | 452 | 1,263 | 854 | 5,355 | +140.11% | +62.36% | -32.38% | +88.94% | +135.0 | **0.714 (0.036)** | 10.60 → 7.15 (`oficial`) | 2.34 | 0.7774 / 1,000 km² |
| 07 Delitos contra la libertad | 469 | 342 | 357 | 375 | 2,628 | -23.88% | -20.04% | +5.04% | +9.65% | +0.3 | 0.048 (1.000) | 3.00 → 3.14 (`oficial`) | 1.03 | 0.3413 / 1,000 km² |
| 08 Delitos contra las personas | 8,453 | 5,784 | 12,054 | 11,136 | 65,559 | +42.60% | +31.74% | -7.62% | +92.53% | +1,036.5 | 0.619 (0.072) | 101.15 → 93.23 (`oficial`) | 30.51 | 1.0137 / 100 km² |
| 09 Delitos contra la propiedad | 21,606 | 14,776 | 21,148 | 22,437 | 139,846 | -2.12% | +3.85% | +6.10% | +51.85% | +924.0 | 0.429 (0.230) | 177.47 → 187.83 (`derivada_pob_implicita`) | 61.47 | 2.0424 / 100 km² |
| 10 Delitos de armas de fuego | 257 | 183 | 222 | 207 | 1,679 | -13.62% | -19.46% | -6.76% | +13.11% | -1.5 | -0.048 (1.000) | 1.86 → 1.73 (`derivada_pob_implicita`) | 0.57 | 0.1884 / 1,000 km² |
| 11 Avasallamientos | 424 | 321 | 154 | 129 | 1,947 | -63.68% | -69.58% | -16.23% | -59.81% | -49.2 | **-0.905 (0.007)** | 1.29 → 1.08 (`derivada_pob_implicita`) | 0.35 | 0.1174 / 1,000 km² |
| *Feminicidio (subtipo de 04)* | 116 | 113 | 84 | 83 | 680 | -27.59% | -28.45% | -1.19% | -26.55% | -6.3 | **-0.810 (0.016)** | 1.41 → 1.39 (`oficial`, pob. fem.) | 0.23 | 0.0756 / 1,000 km²* |

*\*Densidad territorial de feminicidio derivada sobre la superficie nacional exacta (1,098,581 km²).*

**Lectura estructural:**
- **Tres apartados concentran el 84.81% del ACS en 2025(p):** Violencia Familiar (**41.20%**), Propiedad (**29.14%**) y Personas (**14.46%**), seguidos de Libertad Sexual (**11.91%**).
- **Trayectorias divergentes post-COVID:** Mientras Violencia Familiar mostró resiliencia en 2020 (-16.37% vs 2019) pero descendió gradualmente tras 2022 hasta -10.98% debajo de 2019 en 2025(p), los delitos contra la **Propiedad** rebotaron **+51.85%** desde 2020 (y crecieron **+6.10% YoY** en 2025p), mientras **Libertad Sexual (+37.62% 19–25p)** y **Personas (+31.74% 19–25p)** registraron una expansión sostenida hasta 2024 seguida de un ligero ajuste en 2025(p).
- **Tendencias nacionales estadísticamente significativas ($p < 0.05$):** Solo tres series nacionales superan el umbral de significancia en Mann-Kendall sobre 2019–2025(p): **Trata y tráfico** al alza ($\tau = 0.7143, p = 0.0355$, aunque con fuerte caída YoY de -32.38% en 2025p desde el pico de 2024), **Avasallamientos** a la baja ($\tau = -0.9048, p = 0.0069$) y **Feminicidio** a la baja ($\tau = -0.8095, p = 0.0163$).

---

## 4. Evolución Departamental de Alta Connotación Social y Sensibilidad 2019–2024 vs 2019–2025(p)

### 4.1 Desempeño por departamento (Alta Connotación Social)

| Departamento | 2019 | 2020 | 2024 | 2025(p) | Share 2019 → 2025p ($\Delta$ pp) | Var. 19–24 | Var. 19–25p | YoY 24–25p | Theil-Sen | MK $\tau$ ($p$) | Tasa 2019 → 2024 → 2025p |
| :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: | :--- | :--- |
| **Santa Cruz (`BO-S`)** | 30,090 | 23,198 | 28,546 | 28,112 | 40.37% → 36.51% (**-3.86**) | -5.13% | -6.57% | -1.52% | +272.5 | 0.143 (0.764) | 929.50 → 863.12 → 844.61 |
| **La Paz (`BO-L`)** | 13,252 | 10,770 | 17,450 | 17,179 | 17.78% → 22.31% (**+4.53**) | +31.68% | +29.63% | -1.55% | +1,017.0 | **0.714 (0.036)** | 446.62 → 559.21 → 550.23 |
| **Cochabamba (`BO-C`)** | 9,890 | 8,144 | 12,536 | 12,478 | 13.27% → 16.21% (**+2.94**) | +26.75% | +26.17% | -0.46% | +613.0 | 0.619 (0.072) | 488.04 → 588.51 → 584.00 |
| **Tarija (`BO-T`)** | 5,807 | 4,711 | 6,229 | 5,139 | 7.79% → 6.67% (**-1.12**) | +7.27% | -11.50% | -17.50% | +85.6 | 0.333 (0.368) | 1,013.75 → **1,110.79** → **921.05** |
| **Chuquisaca (`BO-H`)** | 3,338 | 2,349 | 4,831 | 4,208 | 4.48% → 5.47% (**+0.99**) | +44.73% | +26.06% | -12.90% | +298.6 | 0.619 (0.072) | 521.35 → 764.68 → 670.23 |
| **Potosí (`BO-P`)** | 4,798 | 3,409 | 3,980 | 3,784 | 6.44% → 4.91% (**-1.52**) | -17.05% | -21.13% | -4.92% | -124.5 | -0.238 (0.548) | 538.04 → 446.28 → 424.64 |
| **Beni (`BO-B`)** | 3,930 | 3,062 | 3,026 | 3,158 | 5.27% → 4.10% (**-1.17**) | -23.00% | -19.64% | +4.36% | -125.5 | -0.429 (0.230) | 803.59 → 563.81 → 584.63 |
| **Oruro (`BO-O`)** | 1,669 | 925 | 1,462 | 1,636 | 2.24% → 2.12% (-0.11) | -12.40% | -1.98% | **+11.90%** | +82.3 | 0.143 (0.764) | 309.60 → 246.83 → 275.63 |
| **Pando (`BO-N`)** | 1,758 | 1,119 | 1,320 | 1,305 | 2.36% → 1.69% (-0.66) | -24.91% | -25.77% | -1.14% | -30.5 | -0.143 (0.764) | **1,182.95** → 909.46 → 885.28 |

- **Brecha volumen vs riesgo relativo:** El eje troncal (Santa Cruz, La Paz y Cochabamba) acumula el **75.03%** de las denuncias nacionales en 2025(p), pero la mayor incidencia poblacional corresponde a **Tarija (921.05 por 100k hab.)**, **Pando (885.28)** y **Santa Cruz (844.61)**. En contraste, **Oruro (275.63)** y **Potosí (424.64)** reportan las tasas de denuncia ACS más bajas del país, aunque Oruro concentra tasas elevadas en delitos específicos de alta gravedad.
- **Divergencia intertemporal:** **La Paz (+29.63% 19–25p; CAGR +4.42%)**, **Cochabamba (+26.17%)** y **Chuquisaca (+26.06%)** protagonizaron la expansión post-pandemia, mientras **Pando (-25.77%)**, **Potosí (-21.13%)** y **Beni (-19.64%)** registraron descensos acumulados de doble dígito frente a 2019. En 2025(p), solo **Oruro (+11.90% YoY)** y **Beni (+4.36% YoY)** aumentaron sus denuncias totales.

### 4.2 Sensibilidad Mann-Kendall: ventana definitiva (2019–2024) vs completa (2019–2025p)

Dado que el tamaño muestral es corto ($n = 6$ en 2019–2024 vs $n = 7$ en 2019–2025p), incorporar el año preliminar 2025(p) produce **25 cambios de categoría de tendencia** sobre las 110 series (el detalle exacto puede reproducirse desde `compute_dept_metrics.py`):

- **Series que pasan a significancia estadística ($p < 0.05$) al añadir 2025(p) (11 series):** Destacan **La Paz en ACS** ($\tau: 0.733, p=0.0603 \rightarrow \tau: 0.714, p=0.0355$) y **Propiedad** ($\tau=0.905, p=0.0069$, que ya era significativa); **Cochabamba** en **Propiedad** ($p: 0.0603 \rightarrow 0.0163$), **Personas** ($p: 0.0603 \rightarrow 0.0355$) y **Libertad** ($p: 0.0603 \rightarrow 0.0163$); **Santa Cruz** en **Personas** al alza ($p: 0.0603 \rightarrow 0.0163$) y **Violencia Familiar** a la baja ($p: 0.1329 \rightarrow 0.0355$); **Oruro** y **Potosí** al alza en **Libertad Sexual** ($p \rightarrow 0.0355$); **Potosí** en **Armas** ($p: 0.0852 \rightarrow 0.0314$); **Chuquisaca** en **Libertad** ($p \rightarrow 0.0163$); **Tarija** al alza en **Trata** ($p \rightarrow 0.0355$) y a la baja en **Avasallamientos** ($p \rightarrow 0.0355$); y **Beni** a la baja en **Propiedad** y **Avasallamientos** ($p: 0.1329 \rightarrow 0.0355$). En la mayoría de estos casos la dirección ya existía en 2019–2024, y el séptimo dato aporta potencia estadística a Mann-Kendall.
- **Series donde 2025(p) atenúa o revierte la tendencia definitiva 2019–2024:** En **Chuquisaca ACS**, la tendencia creciente significativa de 2019–2024 ($\tau = 0.867, p = 0.0242$, +367.7 denuncias/año) deja de ser significativa en 2019–2025p ($\tau = 0.619, p = 0.0715$) debido a la caída de **-12.90% YoY** en 2025(p). A escala nacional, **Violencia Familiar** pasa de pendiente positiva marginal (+14.3/año) en 2019–2024 a negativa (-322.0/año, no sig.) tras la caída de -6.76% en 2025(p), mientras **Delitos contra la Vida** en Beni y Oruro invierte el signo de Theil-Sen de negativo a positivo únicamente por el choque de 2025(p).

En total, **22 series** (3 nacionales y 19 departamentales) resultan estadísticamente significativas ($p < 0.05$) en 2019–2025(p), sobresaliendo reducciones monotónicas perfectas ($\tau = -1.0000, p = 0.0027$) en **Santa Cruz** para **Libertad** (254 → 122) y **Avasallamientos** (246 → 27).

---

## 5. Especialización Delictiva Departamental (*Location Quotient*, LQ)

El cociente de localización ($\text{LQ}_{d,s} = (v_{d,s}/\text{ACS}_d)/(v_{\text{BO},s}/\text{ACS}_{\text{BO}})$) mide la sobre-representación ($\text{LQ} > 1$) o sub-representación ($\text{LQ} < 1$) relativa de cada tipo delictivo respecto a la estructura nacional, neutralizando el tamaño poblacional del departamento:

| Departamento | 03 Viol. Fam. (24 / 25p) | 04 Vida (24 / 25p) | 05 Lib. Sexual (24 / 25p) | 06 Trata (24 / 25p) | 07 Libertad (24 / 25p) | 08 Personas (24 / 25p) | 09 Propiedad (24 / 25p) | 10 Armas (24 / 25p) | 11 Avasall. (24 / 25p) | Feminicidio (24 / 25p) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Beni (`BO-B`)** | 0.44 / 0.57 | **1.91 / 1.64** | 0.93 / 1.12 | 0.71 / 0.80 | **1.40 / 1.37** | 0.96 / 0.79 | **1.93 / 1.61** | **2.01 / 3.18** | **3.07** / 1.13 | 0.63 / 0.29 |
| **Cochabamba (`BO-C`)** | 0.98 / 1.00 | **1.78** / 1.06 | 0.94 / 0.92 | 0.98 / 0.93 | 1.05 / 1.17 | **1.31 / 1.36** | 0.87 / 0.86 | 0.80 / 0.72 | 0.45 / 0.34 | **1.36** / 1.04 |
| **Chuquisaca (`BO-H`)** | 0.84 / 0.83 | 0.36 / 0.30 | 0.96 / 0.88 | 0.40 / 0.64 | **1.98 / 2.68** | 1.10 / 1.08 | **1.26 / 1.28** | 0.22 / 0.18 | 0.53 / 0.57 | 0.59 / 0.44 |
| **La Paz (`BO-L`)** | 1.17 / 1.18 | 0.60 / 0.34 | 1.00 / 0.98 | **1.64 / 1.71** | 0.68 / 0.57 | **1.23** / 1.18 | 0.58 / 0.68 | 0.68 / 0.41 | **1.54 / 2.43** | **1.25 / 1.67** |
| **Pando (`BO-N`)** | 0.61 / 0.65 | **1.59 / 1.47** | 0.86 / 0.98 | 0.10 / 0.69 | 0.51 / 0.16 | 0.71 / 0.75 | **1.86 / 1.63** | **4.61 / 2.28** | **1.56** / 0.46 | 0.00 / 0.00 |
| **Oruro (`BO-O`)** | 1.06 / 1.06 | **3.60 / 6.25** | **1.78 / 1.79** | **2.15 / 2.65** | **1.37 / 1.63** | 0.82 / 0.58 | 0.53 / 0.51 | 0.73 / 1.14 | 0.00 / 0.00 | **5.17 / 3.40** |
| **Potosí (`BO-P`)** | 1.10 / 1.17 | 0.66 / 0.42 | 1.13 / 1.17 | 0.38 / 0.52 | **1.34 / 1.41** | **1.21** / 0.99 | 0.69 / 0.72 | 0.99 / **1.48** | 1.04 / **1.26** | **1.66 / 1.96** |
| **Santa Cruz (`BO-S`)** | 1.03 / 0.96 | 0.84 / **1.24** | 1.06 / 1.03 | 0.83 / 0.62 | 0.97 / 0.89 | 0.72 / 0.80 | 1.11 / 1.15 | 1.07 / 1.16 | 0.74 / 0.57 | 0.50 / 0.59 |
| **Tarija (`BO-T`)** | 0.86 / 0.96 | 0.84 / 0.59 | 0.68 / 0.76 | 0.92 / **1.23** | 0.82 / 0.72 | 0.91 / 0.94 | **1.44 / 1.20** | **1.44 / 1.38** | **1.24** / 0.70 | **1.21** / 0.54 |

Se distinguen **cuatro regímenes territoriales de especialización** consistentes en ambos años:
1. **Tierras bajas y frontera norte/sur (Beni, Pando y Tarija):** Fuerte especialización en **Armas de fuego** (Pando $\text{LQ}=4.61/2.28$; Beni $2.01/3.18$; Tarija $1.44/1.38$) y **Propiedad** (Beni $1.93/1.61$; Pando $1.86/1.63$; Tarija $1.44/1.20$), además de **Delitos contra la vida** en Beni ($1.91/1.64$) y Pando ($1.59/1.47$). En Beni y Pando la participación declarada de Violencia Familiar es baja ($\text{LQ} \approx 0.44\text{–}0.65$), lo cual puede reflejar tanto composición delictiva distinta como menor propensión o cobertura institucional para denunciar violencia intrafamiliar fuera de las capitales.
2. **Altiplano concentrado en delitos graves y de género (Oruro, La Paz, Potosí):** **Oruro** presenta el perfil estructural más extremo del país: pese a tener la menor tasa total de ACS, exhibe los LQ más altos en **Delitos contra la vida (3.60 → 6.25)**, **Feminicidio (5.17 → 3.40)**, **Trata y tráfico (2.15 → 2.65)** y **Libertad Sexual (1.78 → 1.79)**, probablemente asociado a bajo registro de delitos menores/patrimoniales ($\text{LQ Propiedad}=0.51$) y alta visibilidad de casos graves en corredor carretero/fronterizo hacia Chile. **La Paz** lidera en **Trata y tráfico (1.64 → 1.71)** y **Avasallamientos (1.54 → 2.43)**, junto a **Feminicidio (1.25 → 1.67)**. **Potosí** destaca en **Feminicidio (1.66 → 1.96)**, **Libertad (1.34 → 1.41)** y un repunte de **Armas (0.99 → 1.48)** en 2025(p).
3. **Valles (Cochabamba y Chuquisaca):** **Cochabamba** muestra especialización persistente en **Delitos contra las personas / lesiones (1.31 → 1.36)**; **Chuquisaca** sobresale en **Delitos contra la libertad (1.98 → 2.68)** y **Propiedad (1.26 → 1.28)**.
4. **Santa Cruz (`BO-S`):** Por concentrar >36% del total nacional, sus LQ orbitan cerca de `1.0` en casi todos los rubros, con ligera sobre-representación en **Propiedad (1.15)** y **Armas (1.16)** y un salto puntual en **Vida (0.84 → 1.24)** en 2025(p).

---

## 6. Anomalía Crítica 2025(p): Salto en Delitos contra la Vida y Homicidios

En 2025(p), el apartado **04 Delitos contra la vida** registró **964 denuncias** frente a **453** en 2024 (**+511 casos; +112.80% YoY**; tasa de **3.80 → 8.07 por 100k hab.**), revirtiendo una trayectoria descendente 2019–2024 (-8.85%). La desagregación por tipo penal (`4.1.1.2` y `4.2.*.1.2`) y por mes (`4.1.1.4` y `4.2.*.1.3`) en [`anomalias_y_perfiles_departamentales.csv`](tables/anomalias_y_perfiles_departamentales.csv) permite diagnosticar el fenómeno:

### 6.1 Desglose por delito (Nacional) y foco departamental

| Ámbito | Asesinato (24 → 25p) | Homicidio (24 → 25p) | Feminicidio (24 → 25p) | Infanticidio (24 → 25p) | Parricidio (24 → 25p) | Total Vida (24 → 25p) | $\Delta$ Total | % del salto nacional |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | ---: | ---: |
| **Nacional (`BO`)** | 75 → 108 (+44.0%) | **269 → 739 (+174.7%)** | 84 → 83 (-1.2%) | 21 → 28 (+33.3%) | 4 → 6 (+50.0%) | **453 → 964** | **+511** | **100.00%** |
| **Santa Cruz (`BO-S`)** | 17 → 25 (+47.1%) | **97 → 381 (+292.8%)** | 15 → 18 (+20.0%) | 6 → 11 (+83.3%) | 1 → 0 (-100.0%) | 136 → 435 | **+299** | **58.51%** |
| **Oruro (`BO-O`)** | 3 → 8 (+166.7%) | **17 → 112 (+558.8%)** | 8 → 6 (-25.0%) | 2 → 2 (0.0%) | 0 → 0 (—) | 30 → 128 | **+98** | **19.18%** |
| **Cochabamba (`BO-C`)** | 20 → 39 (+95.0%) | 85 → 107 (+25.9%) | 18 → 14 (-22.2%) | 2 → 4 (+100.0%) | 2 → 1 (-50.0%) | 127 → 165 | +38 | 7.44% |
| **Beni (`BO-B`)** | 13 → 15 (+15.4%) | **16 → 48 (+200.0%)** | 2 → 1 (-50.0%) | 2 → 1 (-50.0%) | — | 33 → 65 | **+32** | **6.26%** |
| **La Paz (`BO-L`)** | 6 → 5 (-16.7%) | 23 → 28 (+21.7%) | 23 → 31 (+34.8%) | 8 → 6 (-25.0%) | 0 → 3 (NA) | 60 → 73 | +13 | 2.54% |
| **Pando (`BO-N`)** | 5 → 2 (-60.0%) | **7 → 22 (+214.3%)** | 0 → 0 (—) | 0 → 0 (—) | — | 12 → 24 | **+12** | **2.35%** |
| **Tarija (`BO-T`)** | 8 → 7 (-12.5%) | 13 → 27 (+107.7%) | 8 → 3 (-62.5%) | 0 → 0 (—) | 1 → 1 (0.0%) | 30 → 38 | +8 | 1.57% |
| **Chuquisaca (`BO-H`)** | 1 → 1 (0.0%) | 5 → 10 (+100.0%) | 3 → 2 (-33.3%) | 1 → 2 (+100.0%) | 0 → 1 (NA) | 10 → 16 | +6 | 1.17% |
| **Potosí (`BO-P`)** | 2 → 6 (+200.0%) | 6 → 4 (-33.3%) | 7 → 8 (+14.3%) | 0 → 2 (NA) | 0 → 0 (—) | 15 → 20 | +5 | 0.98% |

### 6.2 Evaluación temporal: ¿estacionalidad, choque puntual o reclasificación preliminar?

1. **Concentración casi exclusiva en *Homicidio*:** El tipo penal *Homicidio* explica el **91.98%** (+470 de +511 casos) de la expansión nacional, elevando su participación dentro del apartado del 59.38% (2024) al 76.66% (2025p), mientras *Feminicidio* se mantuvo prácticamente estable (84 → 83). Solo cuatro departamentos —**Santa Cruz (+299), Oruro (+98), Beni (+32) y Pando (+12)**— explican el **86.30%** del salto total (**Santa Cruz + Oruro = 77.69%**).
2. **Desvanecimiento en el último tramo del año (Ene–Ago vs Sep–Dic):**
   - A nivel nacional, **Enero–Agosto 2025(p)** concentró **733 casos** frente a **274** en Ene–Ago 2024 (**+459 casos; +167.52%**, igual al **89.82%** del salto anual), con picos sostenidos entre marzo y agosto (86–104 casos/mes). En contraste, **Septiembre–Diciembre 2025(p)** sumó **231** frente a **179** en 2024 (**+29.05%**), cerrando diciembre en **41 casos** (frente a 33 en dic-2024 y 43 en dic-2023).
   - En **Santa Cruz**, **95.32%** del salto (+285 de +299 casos) ocurrió entre **enero y agosto** (359 vs 74; promedio **44.9/mes** vs 9.3/mes en 2024), descendiendo bruscamente en septiembre (14 casos) y retornando en **diciembre a 9 casos** (idéntico a dic-2024 = 9).
   - En **Oruro**, **84.69%** del incremento (+83 de +98) ocurrió en Ene–Ago (100 vs 17), con máximos entre marzo y octubre (12–19/mes salvo abril=8 y sept=8), para luego colapsar a **1 caso en noviembre y 0 en diciembre** (vs 1 y 2 en nov–dic 2024).
   - En **Beni** (+123.5% Ene–Ago y +68.8% Sep–Dic) y **Pando** (+114.3% y +80.0%) la elevación fue más pareja a lo largo de 2025(p), pero sobre bases absolutas pequeñas.
3. **Señales administrativas complementarias:** Paralelamente, en el cuadro `4.1.2.1` (víctimas de delitos contra la vida por sexo), los registros con **sexo indeterminado** se multiplicaron por 4.5 (**23 → 105**, subiendo de 5.08% a 10.89% de las víctimas), mientras las víctimas masculinas crecieron de 289 (63.80%) a 630 (65.35%). Asimismo, el cuadro `12.1.8` (*Homicidio no intencional*) también creció en 2025(p) (335 → 448), descartando un simple trasvase desde Apartado 12.

**Diagnóstico:** La combinación de un **salto abrupto restringido al tipo penal *Homicidio***, **hiperconcentrado entre enero y agosto/octubre en Santa Cruz y Oruro**, seguido de un **retorno al nivel histórico en noviembre–diciembre**, y acompañado por un repunte de **sexo indeterminado**, no corresponde a un patrón estacional regular ni a una ola homogénea nacional. Constituye una fuerte señal de **cambio temporal de criterio de registro o inclusión de denuncias/hechos preliminares aún no depurados en 2025(p)** (ej. tentativas, muertes por esclarecer o consolidaciones administrativas de Ene–Ago), que debe tratarse con cautela hasta la publicación de las cifras definitivas de 2025.

---

## 7. Quiebre Poblacional INE REV 2025 y Capacidad Policial Departamental (2024)

### 7.1 Cuantificación del quiebre poblacional 2023 → 2024 y brecha con el Censo 2024 preliminar

A partir de 2024, el OBSCD reemplazó las proyecciones poblacionales previas (INE REV 2020) por las proyecciones **INE REV 2025** ajustadas tras el Censo de Población y Vivienda 2024. La reconstrucción de la población implícita (`2.1.2 / 13.1.1.2 * 100,000`) muestra un ajuste estructural importante entre 2023 y 2024 que distorsiona la comparabilidad directa de las tasas per cápita 2019–2023 frente a 2024–2025(p).

Adicionalmente, el cruce con los cuadros de capacidad policial (`13.4.1.1` servidores por 1,000 hab. y `13.6.1.1` hab. por infraestructura) revela que **estos dos cuadros de 2024 utilizaron la población censal preliminar de 2024 (11,312,620 hab.)**, un **5.34% inferior** a la proyección INE REV 2025 usada para las tasas delictivas de 2024 (**11,916,453 hab.**). Al recuperar el número exacto de efectivos (`31,468`) e infraestructuras (`1,106`) desde los indicadores de superficie (`13.5.1.1` y `13.7.1.1`, basados en `1,098,581 km²` exactos), es posible recalcular tasas policiales comparables sobre la misma base INE REV 2025:

| Ámbito | Sup. (km²) | Pob. Impl. 2023 | Pob. Impl. 2024 (INE REV 25) | Salto 23→24 | Pob. Base Policial (Censo 24 Prel.) | Brecha INE25 vs Censo24 | Efectivos 2024 | Infra. 2024 | Policías / 1k hab. (Ofic. → INE25) | Policías / 100 km² | Hab. / Infra. (Ofic. → INE25) | km² / Infra. | Den. ACS / Policía | Den. ACS / Infra. |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: | :---: | ---: | ---: | ---: |
| **Nacional (`BO`)** | 1,098,581 | 12,169,501 | 11,916,453 | **-2.08%** | 11,312,620 | +5.34% | **31,468** | **1,106** | 2.78 → **2.64** | 2.86 | 10,228 → 10,774 | 993.29 | 2.52 | 71.77 |
| **Pando (`BO-N`)** | 63,827 | 168,776 | 145,141 | **-14.00%** | 130,761 | +11.00% | 919 | 47 | 7.03 → 6.33 | 1.44 | 2,782 → 3,088 | 1,358.02 | 1.44 | 28.09 |
| **Tarija (`BO-T`)** | 37,623 | 610,537 | 560,773 | **-8.15%** | 534,348 | +4.95% | 1,864 | 82 | 3.49 → 3.32 | 4.95 | 6,516 → 6,839 | 458.82 | 3.34 | 75.96 |
| **Chuquisaca (`BO-H`)** | 51,524 | 668,321 | 631,769 | **-5.47%** | 600,132 | +5.27% | 1,460 | 57 | 2.43 → 2.31 | 2.83 | 10,529 → 11,084 | 903.93 | 3.31 | 84.75 |
| **Santa Cruz (`BO-S`)** | 370,621 | 3,486,624 | 3,307,311 | **-5.14%** | 3,115,386 | +6.16% | 4,920 | 204 | **1.58 → 1.49** | 1.33 | 15,272 → 16,212 | 1,816.77 | **5.80** | **139.93** |
| **Potosí (`BO-P`)** | 118,218 | 924,775 | 891,824 | -3.56% | 856,419 | +4.13% | 1,659 | 100 | 1.94 → 1.86 | 1.40 | 8,564 → 8,918 | 1,182.18 | 2.40 | 39.80 |
| **Cochabamba (`BO-C`)** | 55,631 | 2,147,205 | 2,130,137 | -0.79% | 2,005,373 | +6.22% | 5,059 | 108 | 2.52 → 2.38 | **9.09** | **18,568 → 19,723** | 515.10 | 2.48 | 116.07 |
| **La Paz (`BO-L`)** | 133,985 | 3,079,980 | 3,120,478 | **+1.31%** | 3,022,566 | +3.24% | **11,818** | **341** | 3.91 → 3.79 | 8.82 | 8,864 → 9,151 | 392.92 | 1.48 | 51.17 |
| **Beni (`BO-B`)** | 213,564 | 525,741 | 536,703 | **+2.09%** | 477,441 | **+12.41%** | 1,257 | 52 | 2.63 → 2.34 | 0.59 | 9,182 → 10,321 | **4,107.00** | 2.41 | 58.19 |
| **Oruro (`BO-O`)** | 53,588 | 557,542 | 592,317 | **+6.24%** | 570,194 | +3.88% | 2,512 | 115 | 4.41 → 4.24 | 4.69 | 4,958 → 5,151 | 465.98 | **0.58** | **12.71** |

### 7.2 Lectura operativa del cruce policial 2024

1. **Asimetría extrema en carga operativa y cobertura territorial:** **La Paz** concentra el **37.56%** de los efectivos del país (11,818 de 31,468) pese a representar el 21.98% de las denuncias ACS de 2024, resultando en solo **1.48 denuncias/policía**. En el extremo opuesto, **Santa Cruz** concentra el **35.96%** de las denuncias nacionales pero solo dispone del **15.63%** de los efectivos (4,920 policías), soportando **5.80 denuncias por policía** (2.3× el promedio nacional y **10×** la carga de **Oruro = 0.58**) y **139.93 denuncias por infraestructura policial** (con **1,816.77 km²** por unidad). **Cochabamba** enfrenta la mayor presión demográfica por unidad física (**19,723 hab./infraestructura** bajo INE REV 2025; 116.07 denuncias/infraestructura) y a la vez la mayor densidad territorial de policías (**9.09/100 km²**). En tierras bajas orientales, **Beni** presenta la mayor dispersión territorial del país (**4,107.00 km² por infraestructura**; **0.59 policías por 100 km²**).
2. **Relación transversal entre dotación policial y tasa delictiva (sin causalidad):** A través de los 9 departamentos en 2024, la correlación transversal entre tasa ACS y dotación policial por 1,000 hab. es prácticamente nula ($r = 0.1322$, Spearman $\rho = -0.0167$; y $r = 0.1083$, $\rho = 0.0000$ tras recalcular con INE REV 2025), reflejando el cruce de casos extremos: **Pando** tiene simultáneamente la mayor dotación per cápita (7.03 / 6.33) y la segunda tasa ACS más alta (909.46), mientras **Santa Cruz** combina alta tasa (863.12) con la menor dotación per cápita (1.58 / 1.49), y **Oruro** combina alta dotación (4.41 / 4.24) con la menor tasa de denuncias (246.83). En contraste, la tasa ACS se asocia positivamente con la carga de **denuncias por policía** ($r = 0.5635, \rho = 0.6000$).
3. **Efecto mecánico del quiebre poblacional en tasas 2023→2024:** En **Pando (-14.00%)** y **Tarija (-8.15%)**, la contracción del denominador poblacional elevó artificialmente sus tasas por 100,000 hab. a partir de 2024 (en Tarija, la tasa ACS pasó de 1,013.75 en 2019 a 1,110.79 en 2024 pese a crecer solo +7.27% en volumen), mientras en **Oruro (+6.24%)** el aumento poblacional deprimió la tasa calculada.

---

## 8. Concentración Capital–Resto, Perfiles Demográfico-Temporales y Contexto UNODC ALC

### 8.1 Peso de las capitales departamentales (+ El Alto en La Paz)

En [`anomalias_y_perfiles_departamentales.csv`](tables/anomalias_y_perfiles_departamentales.csv) (bloque `capital_vs_resto`, armonizado a `sum9` en 2025p), las **9 capitales + El Alto** concentran **69.47%** (2019), **68.11%** (2024) y **67.88%** (2025p: 52,268 de 76,999) del total nacional de ACS, mostrando una leve desconcentración paulatina hacia municipios intermedios/rurales (-1.59 pp entre 2019 y 2025p):

- **Departamentos monocéntricos (>85%):** **Cobija** concentra el **96.40%** de Pando en 2025(p), **Sucre** el **90.28%** de Chuquisaca (baja desde 96.85% en 2019), **Oruro** el **89.18%** (sube desde 81.85%) y la conurbación **La Paz + El Alto** el **87.10%** de La Paz (**La Paz 50.16%** y **El Alto 36.94%** en 2025p).
- **Departamentos con mayor peso del resto municipal:** **Cochabamba** capital concentra apenas **51.75%** (frente a 48.25% del resto, incluyendo Quillacollo, Sacaba y Trópico), **Trinidad** **51.23%** de Beni (cae desde 63.89% en 2019; Riberalta y provincias absorben 48.77%), **Tarija** **59.62%** y **Santa Cruz de la Sierra** **60.79%** (cae desde 65.79% en 2019 por el peso creciente de la mancha metropolitana y provincias cruceñas).

### 8.2 Perfil demográfico y temporal nacional

- **Feminización de la victimización en violencia familiar y sexual:** Las mujeres representan el **92.83%** de las víctimas de **Violencia Familiar** en 2025(p) (29,447 de 31,723; alza sostenida desde 89.01% en 2019) y el **94.23%** en **Delitos contra la Libertad Sexual** (8,645 de 9,174). Por vínculo víctima–agresor (`3.1.2.4`), la pareja o expareja (*concubina(o)*, *ex pareja*, *cónyuge*, *pareja*, *ex cónyuge*) concentra el **73.13%** en 2024 y **72.33%** en 2025(p) (destacando *concubina(o)* con 34.12% y *ex pareja* con 19.32%).
- **Brecha etaria crítica:** En **Violencia Familiar** el pico recae en **Mujeres de 18–29 años** (**30.65%** del total en 2024; **29.51%** en 2025p), mientras en **Delitos contra la Libertad Sexual** la franja más afectada es **Mujeres de 0–17 años** (**58.97%** en 2024; **56.67%** en 2025p — más de la mitad de todas las denuncias nacionales). En contraste, en **Delitos contra la vida** predominan víctimas hombres (**63.80%** en 2024; **65.35%** en 2025p) y en **Trata y tráfico** la participación femenina reportada cayó transitoriamente en 2024 (34.13% por 680 casos con sexo indeterminado) y retornó a **66.04%** en 2025(p).
- **Estacionalidad mensual y artefacto temporal en 2025(p):** Sumando los 9 apartados mensuales (`*.1.1.4` y `11.1.1.3`), el pico anual fue **Septiembre** en 2019 (6,840; 9.18% vs valle noviembre 4,747), **Octubre** en 2024 (7,159; 9.02% vs valle febrero 6,176) y **Marzo** en 2025(p) (6,704; 8.71% vs valle agosto 6,026). Por franja horaria (`*.1.1.5` en apartados 03–10), **18:00–23:59** es consistentemente la franja pico (**28.51%** en 2019; **24.89%** en 2024; **26.27%** en 2025p). Sin embargo, por día de la semana se detecta un **artefacto de registro en 2025(p)**: mientras en 2019 el pico era **Domingo > 18:00–23:59** (3,821 casos; domingo = 16.88%) con **4,464** casos de día *Indeterminado*, y en 2024 el *Indeterminado* ascendió a **7,595** (concentrado en Violencia Familiar = 4,362 y Libertad Sexual = 3,172), en **2025(p) el día *Indeterminado* cayó a apenas 2 casos** y las denuncias se desplazaron a **Lunes–Viernes** (pico **Lunes > 18:00–23:59** con 3,442 casos; Lunes = 17.27%). Esto apunta a que en la extracción preliminar de 2025(p) los hechos sin día declarado probablemente se imputaron al día de recepción de la denuncia en días hábiles.

### 8.3 Contexto comparativo UNODC en América Latina y el Caribe (`1.1.1`–`1.1.5`)

| Cuadro UNODC | Indicador y año | Valor Bolivia | Mediana ALC | Puesto Bolivia / $N$ países | Comparación regional |
| :--- | :--- | ---: | ---: | :---: | :--- |
| `1.1.1` | Homicidio intencional, número (2024) | 453 | 493 | **17 / 29** | Por debajo de Paraguay (477), Chile (1,207) y Argentina (1,802); líder Brasil (39,625). |
| `1.1.2` | Tasa homicidio intencional por 100k hab. (2024) | **3.65** | 18.13 | **28 / 29** | Segunda tasa más baja de ALC, solo sobre El Salvador (3.30) y debajo de Argentina (3.94), Surinam (4.26), Chile (6.11) y Paraguay (6.88). |
| `1.1.3` | Violencia sexual, número (2024) | 9,705 | 6,143 | **6 / 19** | Sexto mayor volumen tras Brasil, México, Argentina, Colombia y Ecuador. |
| `1.1.4` | Tasa violencia sexual por 100k hab. (2024) | **81.44** | 73.58 | **9 / 19** | Nivel medio-alto en ALC (+10.7% sobre la mediana); debajo de Paraguay (89.65) y Ecuador (84.35), pero sobre Argentina (73.08), Brasil (65.33), México (63.41) y Colombia (46.64). |
| `1.1.5` | Trata de personas, número (2023) | **708** | 105 | **1 / 11** | **Advertencia metodológica:** supera a Brasil (371) y Perú (308) porque las estadísticas policiales bolivianas de trata pueden incluir denuncias de *personas desaparecidas*. |

*Nota final sobre convergencia con la anomalía 2025(p):* Si el salto preliminar de Delitos contra la Vida de 2025(p) (**964 casos**, tasa **8.07 por 100k hab.**) se consolidara como definitivo, Bolivia duplicaría su tasa frente al nivel de 2024 (3.80 en OBSCD / 3.65 en UNODC), superando las tasas 2024 de Chile (6.11) y Paraguay (6.88); por ello resulta prioritario auditar y depurar la serie preliminar de *Homicidio* en Santa Cruz, Oruro, Beni y Pando antes de extraer conclusiones sobre un cambio estructural de la violencia letal.
