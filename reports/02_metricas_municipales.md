# Análisis Municipal y de Concentración Espacial de las Denuncias de Alta Connotación Social (OBSCD Bolivia, 2019–2025p)

## 1. Resumen ejecutivo y arquitectura de datos

El presente informe analiza la distribución, dinámica temporal y concentración espacial de las denuncias de delitos de Alta Connotación Social (ACS) a escala municipal en Bolivia para el período **2019–2025(p)**, procesado íntegramente en Python estándar mediante [compute_muni_metrics.py](file:///workspace/obscd/analysis/compute_muni_metrics.py) a partir de [obscd_dossier.csv](file:///workspace/obscd/data/processed/obscd_dossier.csv), [dim_cuadros.csv](file:///workspace/obscd/data/processed/dimensiones/dim_cuadros.csv), [dim_territorios.csv](file:///workspace/obscd/data/processed/dimensiones/dim_territorios.csv) y [territorio.md](file:///workspace/obscd/okf/concepts/dimensions/territorio.md).

**Hallazgos principales:**

1. **Macro-concentración en las 10 ciudades principales:** Las 9 capitales de departamento más El Alto reúnen el **68.11%** de todas las denuncias nacionales de ACS en 2024 (**54,063** de **79,380**) y el **67.88%** en el preliminar 2025(p) (**52,268** de **76,999** reconciliados; promedio diario conjunto de **148.12 denuncias/día** en 2024 sobre **11,474.2 km²**). En siete años acumulados (2019–2025p), estas diez urbes concentran la mayor parte del volumen registrado en Trata y tráfico de personas (**81.24%** en 2024; **84.54%** en 2025p), Delitos contra las personas (**72.76%** en 2024) y Delitos contra la propiedad (**71.40%** en 2024).
2. **Divergencia de tendencias urbanas (2019–2024 vs 2019–2025p):** El agregado de las 10 ciudades creció **+4.42%** entre 2019 y 2024 (51,774 → 54,063) y se ubica **+0.95%** sobre 2019 en 2025(p) (52,268; rebote post-COVID **+31.38%** frente a 2020). Sin embargo, muestra dos dinámicas opuestas: expansión sostenida y estadísticamente significativa en **La Paz** (Theil-Sen `+537.67` denuncias/año, Mann-Kendall $p = 0.0227$ en 2019–2025p; **+26.13%**), **Cochabamba** (`+367.60`/año, $p = 0.0163$; **+34.63%**) y **El Alto** (`+491.20`/año, $p = 0.0715$; **+33.29%**), frente a contracción significativa en **Trinidad** (`-47.00`/año, $p = 0.0355$; **-35.56%**) y caídas acumuladas en **Cobija** (**-26.26%**) y **Potosí** (**-19.12%**).
3. **Efecto mecánico del quiebre poblacional INE REV 2025 (2023→2024):** La actualización post-Censo 2024 redujo la población implícita conjunta de las 10 ciudades en **-16.17%** (**-1,041,983** habitantes: de **6,445,563** en 2023 a **5,403,580** en 2024). El recorte alcanzó **-35.44%** en Cobija (`92,443 → 59,682`), **-19.18%** en La Paz, **-19.14%** en Cochabamba y **-19.10%** en El Alto. Como consecuencia, Cobija presenta la tasa de ACS más alta del país en 2024 (**2,136.32** por 100 mil hab., frente a `1,444.13` en 2023) a pesar de que sus denuncias absolutas bajaron `-4.49%` entre 2023 y 2024.
4. **Cinturones metropolitanos, corredores productivos y fronteras fuera de las capitales:** En los 80 cuadros departamentales por municipio (`*.2.<depto>.1.1`), los municipios metropolitanos **Warnes** (`1,882` en 2024; `1,995` en 2025p, 8/9 apartados) y **Sacaba** (`1,552` → `1,661`, **+46.28%** en 2019–2024, 8/9), el centro agroindustrial **Montero** (`1,581` → `1,798`, 8/9), el puerto fronterizo **Yacuiba** (`1,405` en 2024 con 9/9 apartados, **+71.55%** en 2019–2024 y `-32.38%` YoY en 2025p) y **Quillacollo** (`1,317`, 8/9) superan en volumen absoluto a capitales como Oruro o Cobija. En Beni, **Riberalta** (9/9) repuntó **+41.22%** YoY en 2025(p) (`723 → 1,021`).
5. **Anomalía municipal 2025(p) en *Delitos contra la vida*:** El salto nacional de `453` (2024) a `964` (2025p, `+511` casos) se explica en **77.9%** (`+398` casos) por las 10 ciudades principales (`151 → 549`, **+263.58%**) y está impulsado por **Santa Cruz de la Sierra** (`34 → 262`, **+228** casos, **+670.59%**) y **Oruro** (`21 → 120`, **+99**, **+471.43%**), seguidos por **Cochabamba** (`29 → 58`), **Riberalta** (`12 → 37`) y **Warnes** (`23 → 46`). El patrón mensual muestra una meseta anómala de enero a agosto/octubre y normalización brusca en noviembre-diciembre en Santa Cruz y Oruro, compatible con una reclasificación o depuración pendiente de registros preliminares de homicidio (`269 → 739` nacional).
6. **Concentración espacial dual:** Los departamentos con menor red urbana intermedia presentan concentración extrema en su capital (Pando `CR1` medio **96.6%**, `HHI_inf` medio **9,365.7**; Chuquisaca **82.6%**, `HHI_inf` **7,225.0**; Oruro **80.5%**, `HHI_inf` **7,183.3**), mientras Santa Cruz (`CR1` medio **50.0%**, `HHI_inf` **3,203.7**; con avasallamientos dispersos en `CR1 = 9.76%` y `HHI_inf = 761.5`), Cochabamba (**50.0%**, **2,943.7**), Beni (**42.0%**, **3,540.4**) y La Paz (bicefalia La Paz + El Alto: `CR1` medio **43.5%**, pero `La Paz + El Alto` alcanza **75%–96%**) exhiben policentrismo metropolitano, fronterizo o productivo.

### Entregables generados

- Script reproducible: [compute_muni_metrics.py](file:///workspace/obscd/analysis/compute_muni_metrics.py)
- Capitales y El Alto (110 filas): [metricas_capitales_y_el_alto.csv](file:///workspace/obscd/reports/tables/metricas_capitales_y_el_alto.csv)
- Serie municipal completa (500 filas): [metricas_municipales_completas.csv](file:///workspace/obscd/reports/tables/metricas_municipales_completas.csv)
- Cobertura de las 114 entradas municipales: [resumen_municipios_cobertura.csv](file:///workspace/obscd/reports/tables/resumen_municipios_cobertura.csv)
- Concentración espacial departamental (243 filas): [concentracion_espacial_municipal.csv](file:///workspace/obscd/reports/tables/concentracion_espacial_municipal.csv)

---

## 2. Metodología, reconciliación y armonización 2025(p)

### 2.1 Reglas anti-doble-conteo y reconciliaciones verificadas

Se aplicaron filtros estrictos sobre [obscd_dossier.csv](file:///workspace/obscd/data/processed/obscd_dossier.csv): `es_total == 'False'`, `nivel == '0'`, `sujeto_estadistico == 'hecho_denunciado'`, separación por `unidad_id` y verificación de unicidad sobre `(cuadro, anio, categoria_concepto_id)`. El script ejecuta `assert` obligatorios con código de salida `0`:

1. **Reconciliación vertical en 2019–2024 (definitivo):** Para las 10 ciudades y los 6 años definitivos (`2019–2024`), la suma de los 9 apartados de capitales (`3.1.1.3`, `4.1.1.3`, `5.1.1.3`, `6.1.1.3`, `7.1.1.3`, `8.1.1.3`, `9.1.1.3`, `10.1.1.3`, `11.1.1.2`) coincide exactamente (`diff == 0`) con el cuadro maestro `2.1.3` (y lo mismo ocurre a escala departamental entre `2.1.2` y `3.1.1.1..11.1.1.1`).
2. **Armonización 2025(p) (Opción A):** En el preliminar `2025(p)`, los archivos fuente revisados con sufijo `*_0.xlsx` del Apartado 05 (`5.1.1.1`, `5.1.1.3`, `5.2.*.1.1`) y las tasas de ACS (`13.1.1.2_0.xlsx`, `13.1.1.3_0.xlsx`) incorporaron una depuración de `-64` casos nacionales (`-33` en las 10 ciudades) que no fue propagada a los cuadros generales `2.1.1`, `2.1.2`, `2.1.3`, `13.2.1.3` ni `13.3.1.3`/`13.3.4.2`:
   - `2.1.3` publicado suma **52,301** denuncias en las 10 ciudades, mientras la suma de los 9 apartados (`sum9_cap`) es **52,268** (`diff = 33`: Santa Cruz de la Sierra `+14`, La Paz `+9`, El Alto `+4`, Oruro `+4`, Cochabamba `+1`, Tarija `+1`).
   - En consistencia con `13.1.1.3_0.xlsx` (cuya población implícita en 2025 iguala con error `< 0.001` hab. a la de `3.1.1.3 / 13.1.2.2` y `5.1.1.3 / 13.1.4.3` únicamente usando `sum9_cap = 52,268`), se adopta `sum9` (**52,268** en las 10 ciudades; **76,999** nacional) como valor reconciliado de `alta_connotacion_social` en `2025(p)`, denominador de `share_nac_2025p_pct` y `lq_vs_10ciudades_2025p`, y numerador de `pob_implicita_2025p`. En `metricas_capitales_y_el_alto.csv`, las columnas `prom_diario_acs_2025p` (`13.2.1.3`) y `densidad_100km2_2025p` (`13.3.1.3`, `13.3.4.2`) conservan los valores oficiales publicados por el OBSCD (calculados sobre las cifras previas sin revisar).
3. **Consistencia horizontal de los 89 pares de traslape (2019–2025):** En los **89 pares** `(cuadro *.2.<depto>.1.1, ciudad capital/El Alto)` presentes en los 80 cuadros departamentales por municipio (9 capitales + El Alto × 9 apartados menos `BO-H:SUCRE` en `9.2.1.1.1` inexistente = `89`), los valores coinciden exactamente (`diff == 0`) con `*.1.1.3`/`11.1.1.2` en los 7 años **2019–2025**. Asimismo, la suma municipal de cada uno de los 80 cuadros `*.2.<depto>.1.1` iguala exactamente (`diff == 0`) al total departamental en `*.1.1.1`.

### 2.2 Métricas estadísticas y tasas derivadas

- **Ventanas de análisis:** Por el carácter preliminar de `2025(p)`, toda variación se reporta tanto en ventana definitiva **2019–2024** (`var_2019_2024_pct`, `cagr_2019_2024_pct`) como en serie completa **2019–2025(p)** (`var_2019_2025p_pct`, `cagr_2019_2025p_pct`), junto con el cambio interanual **YoY 2024→2025(p)** y el **rebote 2020→2025(p)**.
- **Tendencias no paramétricas:** Pendiente mediana de **Theil-Sen** (denuncias/año) y prueba bilateral de **Mann-Kendall** ($\tau_b$ y valor-$p$ con corrección por empates y continuidad) sobre 2019–2025(p), evaluando sensibilidad frente a 2019–2024.
- **Tasas oficiales vs. derivadas:** Las tasas por 100,000 hab. son **oficiales** en ACS (`13.1.1.3`), Violencia Familiar (`13.1.2.2`), Vida (`13.1.3.3`), Libertad Sexual (`13.1.4.3`), Trata (`13.1.5.3`) y Libertad (`13.1.6.3`). Para los apartados sin cuadro municipal de tasa poblacional (`08` Personas, `09` Propiedad, `10` Armas de Fuego y `11` Avasallamientos), se calcula `tasa_100k_derivada_pob_implicita` dividiendo entre la población implícita anual (`sum9_cap / 13.1.1.3 × 100,000`) y etiquetando `tasa_100k_fuente = 'derivada_pob_implicita'`. De igual modo, `11_avasallamientos` carece de `13.3.10.2`, por lo que su densidad por 100 km² se deriva mediante la superficie implícita constante de cada municipio (`2.1.3 / 13.3.1.3 × 100`).

---

## 3. Ranking, tasas y especialización de las 9 capitales y El Alto

### 3.1 Ranking por volumen, participación y tendencia de ACS (2019–2025p)

| Ciudad (Municipio) | 2019 | 2020 | 2024 | 2025p | Peso depto 2024 (%) | Peso nac 2024 (%) | Var 19–24 (%) | Var 19–25p (%) | YoY 24–25p (%) | Rebote 20–25p (%) | Theil-Sen (19–25p) | MK $p$ (19–25p) | MK $p$ (19–24) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Santa Cruz de la Sierra | 19,795 | 15,064 | 17,617 | 17,090 | 61.71 | 22.19 | -11.00 | -13.67 | -2.99 | +13.45 | +74.25 | 1.0000 | 1.0000 |
| La Paz | 6,832 | 5,611 | 7,922 | 8,617 | 45.40 | 9.98 | +15.95 | +26.13 | +8.77 | +53.57 | +537.67 | **0.0227** | 0.0852 |
| El Alto | 4,761 | 3,890 | 7,091 | 6,346 | 40.64 | 8.93 | +48.94 | +33.29 | -10.51 | +63.14 | +491.20 | 0.0715 | 0.0603 |
| Cochabamba | 4,796 | 4,263 | 6,634 | 6,457 | 52.92 | 8.36 | +38.32 | +34.63 | -2.67 | +51.47 | +367.60 | **0.0163** | **0.0242** |
| Sucre | 3,233 | 2,267 | 4,447 | 3,799 | 92.05 | 5.60 | +37.55 | +17.51 | -14.57 | +67.58 | +242.80 | 0.3675 | 0.2597 |
| Tarija | 3,609 | 2,831 | 3,575 | 3,064 | 57.39 | 4.50 | -0.94 | -15.10 | -14.29 | +8.23 | +46.60 | 1.0000 | 0.4524 |
| Potosí | 3,165 | 2,194 | 2,550 | 2,560 | 64.07 | 3.21 | -19.43 | -19.12 | +0.39 | +16.68 | +4.33 | 1.0000 | 1.0000 |
| Trinidad | 2,511 | 1,813 | 1,665 | 1,618 | 55.02 | 2.10 | -33.69 | -35.56 | -2.82 | -10.76 | -47.00 | **0.0355** | 0.1329 |
| Oruro | 1,366 | 763 | 1,287 | 1,459 | 88.03 | 1.62 | -5.78 | +6.81 | +13.36 | +91.22 | +101.00 | 0.3675 | 0.7071 |
| Cobija | 1,706 | 1,088 | 1,275 | 1,258 | 96.59 | 1.61 | -25.26 | -26.26 | -1.33 | +15.62 | -38.50 | 0.7639 | 1.0000 |
| **Total 10 Ciudades** | **51,774** | **39,784** | **54,063** | **52,268** | **NA** | **68.11** | **+4.42** | **+0.95** | **-3.32** | **+31.38** | **+1,232.00** | **0.1331** | **0.1329** |

Fuente: [metricas_capitales_y_el_alto.csv](file:///workspace/obscd/reports/tables/metricas_capitales_y_el_alto.csv). En 2025p, `Total 10 Ciudades` usa `sum9_cap = 52,268` sobre `76,999` nacional (`67.88%`).

- **Desacople entre volumen absoluto y trayectoria:** **Santa Cruz de la Sierra** domina el volumen nacional (22.2% del total de Bolivia; 48.27 denuncias/día en 2024), pero su nivel se mantiene por debajo de 2019 (`-11.00%` en 2024; `-13.67%` en 2025p). En contraste, el eje **La Paz–El Alto–Cochabamba** concentra el crecimiento estructural: entre 2019 y 2024 sumaron **+5,258** denuncias netas adicionales (`El Alto +2,330`, `Cochabamba +1,838`, `La Paz +1,090`). En **La Paz**, el avance continúa en 2025(p) (`+8.77%` YoY, impulsado por propiedad `1,787 → 2,622`) haciendo estadísticamente significativa la tendencia en 7 años ($p = 0.0227$). En **Trinidad**, la caída continua convierte la serie en un descenso significativo ($p = 0.0355$ en 2019–2025p) y es la única capital que en 2025(p) permanece **-10.76%** por debajo incluso de su registro pandémico de 2020.

### 3.2 Tasas por 100 mil habitantes, densidad territorial y quiebre censal INE REV 2025

| Ciudad | Sup. implícita (km²) | Pob. implícita 2023 | Pob. implícita 2024 | Quiebre 23→24 (%) | Tasa ACS 2019 | Tasa ACS 2024 | Tasa ACS 2025p | Densidad ACS 2024 (/100 km²) | Prom. diario 2024 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Cobija | 450.0 | 92,443 | 59,682 | **-35.44** | 2,042.67 | **2,136.32** | **2,076.39** | 283.33 | 3.49 |
| Sucre | 1,683.0 | 367,216 | 308,963 | -15.86 | 947.38 | **1,439.33** | 1,230.02 | 264.23 | 12.18 |
| Tarija | 2,065.0 | 278,002 | 250,371 | -9.94 | 1,405.80 | **1,427.88** | 1,225.12 | 173.12 | 9.79 |
| Trinidad | 1,880.1 | 169,883 | 141,213 | -16.88 | 1,611.95 | 1,179.07 | 1,134.74 | 88.56 | 4.56 |
| Potosí | 1,190.0 | 274,084 | 226,062 | -17.52 | 1,240.20 | 1,128.01 | 1,125.56 | 214.29 | 6.99 |
| Santa Cruz de la Sierra | 1,291.0 | 1,938,576 | 1,708,237 | -11.88 | 1,102.92 | 1,031.30 | 997.81 | 1,364.60 | 48.27 |
| La Paz | 2,027.0 | 967,461 | 781,856 | **-19.18** | 739.40 | 1,013.23 | 1,110.33 | 390.82 | 21.70 |
| Cochabamba | 286.0 | 871,058 | 704,327 | **-19.14** | 591.12 | 941.89 | 918.38 | **2,319.58** | 18.18 |
| El Alto | 345.2 | 1,129,089 | 913,401 | **-19.10** | 453.57 | 776.33 | 697.60 | **2,053.93** | 19.43 |
| Oruro | 257.0 | 357,751 | 309,468 | -13.50 | 409.41 | 415.87 | 470.87 | 500.78 | 3.53 |
| **Total 10 Ciudades** | **11,474.2** | **6,445,563** | **5,403,580** | **-16.17** | **862.05** | **1,000.50** | **967.75** | **471.17** | **148.12** |

- **Lectura crítica del quiebre INE REV 2025:** Las diez ciudades sufrieron una revisión censal a la baja en 2024 respecto a las proyecciones INE REV 2020 vigentes hasta 2023. En **Cobija**, la reducción de un tercio del denominador (`-35.44%`) elevó la tasa de ACS de `1,444.13` (2023) a `2,136.32` (2024) mientras las denuncias bajaban (`1,335 → 1,275`). En **Santa Cruz de la Sierra** (`-11.88%` poblacional), **Potosí** (`-17.52%`) y **Trinidad** (`-16.88%`), las tasas de 2024 subieron respecto a 2023 aun con caídas en volumen absoluto. Por tanto, **ninguna comparación directa de tasas 2019–2023 vs. 2024–2025p debe interpretarse sin aislar el quiebre del denominador**.
- **Densidad territorial vs. incidencia per cápita:** En municipios territorialmente compactos como **Cochabamba** (`286.0 km²`) y **El Alto** (`345.2 km²`), la densidad delictiva supera las **2,000 denuncias por 100 km²** (`2,319.58` y `2,053.93`), muy por encima de **Santa Cruz de la Sierra** (`1,364.60`), **Oruro** (`500.78`) o **La Paz** (`390.82`, cuya jurisdicción incluye extensas zonas rurales de Zongo y Hampaturi).

### 3.3 Especialización relativa (*Location Quotient* frente al agregado de 10 ciudades) y tasas derivadas

El análisis de *Location Quotients* (`LQ`) revela perfiles delictivos claramente diferenciados entre las 10 ciudades (en todos los apartados `08`–`11` las tasas por 100k son **derivadas** con población implícita):

- **Cobija (perfil fronterizo-patrimonial y armas):** Mayor tasa derivada de **Armas de fuego** (`28.48/100k` en 2024, `LQ = 6.553`; `11.55/100k` en 2025p, `LQ = 3.305`), mayor tasa de **Propiedad** (`1,092.46/100k` en 2024, `LQ = 1.831`; `1,018.39/100k` en 2025p, `LQ = 1.587`), mayor tasa oficial de **Libertad sexual** (`199.39` en 2024 → `211.27/100k` en 2025p) y **Delitos contra la vida** (`18.43` → `39.61/100k`, `LQ = 3.089` en 2024).
- **Oruro (perfil de alta connotación interpersonal y salto 2025 en Vida):** Exhibe la especialización extrema más persistente en **Delitos contra la vida** (`LQ = 5.842` en 2024, `6.79/100k`; **`LQ = 7.830`** en 2025p, `38.73/100k`), **Libertad sexual** (`LQ = 1.922` / `2.029`, pese a una tasa moderada de `84.66`–`95.85/100k` por su bajo volumen patrimonial) y **Trata y tráfico** (`LQ = 1.842` / `2.233`), junto a un marcado subregistro o baja incidencia relativa en Propiedad (`LQ = 0.495` / `0.457`).
- **El Alto y Cochabamba (lesiones e integridad personal):** **El Alto** lidera la especialización en **Delitos contra las personas** (lesiones; tasa derivada `232.10/100k` en 2024, `LQ = 1.843`; `189.63/100k` en 2025p, `LQ = 1.773`; densidad `614.07/100 km²`), además de **Trata y tráfico** (`LQ = 1.360` / `1.608`) y **Avasallamientos** (`LQ = 1.830` / `1.544`, densidad derivada `5.21/100 km²`), con bajísimo peso de Propiedad (`LQ = 0.376` / `0.313`, `81.45/100k`). **Cochabamba** comparte especialización en **Personas** (`202.32/100k` en 2024, `LQ = 1.324`; `LQ = 1.382` en 2025p).
- **La Paz (trata, violencia familiar y avasallamientos):** Tasa oficial más alta de **Trata y tráfico** en 2024 (`32.74/100k`, `LQ = 1.703`; `21.39/100k` en 2025p, `LQ = 1.395`), alta tasa de **Violencia familiar** (`541.40/100k` en 2024, `LQ = 1.263`; `531.78` en 2025p) y **Avasallamientos** (`LQ = 1.911` → `2.843`).
- **Sucre, Tarija y Trinidad (patrimonial y libertad):** **Sucre** destaca en **Delitos contra la libertad** (`12.95` → `15.86/100k`, `LQ = 2.069` → `2.869`) y **Propiedad** (`506.86` → `490.84/100k`, `LQ = 1.261` → `1.291`). **Tarija** (`651.03/100k`, `LQ = 1.632` en 2024) y **Trinidad** (`600.51/100k`, `LQ = 1.823` en 2024; además `LQ = 2.066` en Armas en 2024) tienen su perfil dominado por delitos patrimoniales.

---

## 4. Municipios no capitales: focos metropolitanos, fronterizos, productivos y mineros

> **Regla de cobertura:** De las **114 entradas municipales** de `dim_territorios.csv` (**10** capitales+El Alto, **95** municipios nominales no capitales y **9** agregados `Resto de municipios`), solo las 10 ciudades de `2.1.3` cuentan con total exacto de ACS. Los 95 municipios nominales no capitales reportan entre **1 y 9 apartados** en `*.2.<depto>.1.1`; sus totales son **sumas parciales** (`suma_parcial_reportados_*`) y nunca deben compararse como totales completos sin controlar `apartados_reportados_de_9` (ver [resumen_municipios_cobertura.csv](file:///workspace/obscd/reports/tables/resumen_municipios_cobertura.csv) y [metricas_municipales_completas.csv](file:///workspace/obscd/reports/tables/metricas_municipales_completas.csv)).

| Tipología territorial | N° munis | Ejemplos líderes por volumen parcial 2024 | Apartados | Suma parcial 2019 | Suma parcial 2024 | Suma parcial 2025p | Var 19–24 (%) | YoY 24–25p (%) | Apartado principal 2024 |
| :--- | ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| Metropolitano | 14 (13 sin El Alto) | **Warnes** (`BO-S`) | 8/9 | 1,831 | 1,882 | 1,995 | +2.79 | +6.00 | Violencia Familiar |
| Metropolitano | — | **Sacaba** (`BO-C`) | 8/9 | 1,061 | 1,552 | 1,661 | **+46.28** | +7.02 | Violencia Familiar |
| Metropolitano | — | **Quillacollo** (`BO-C`) | 8/9 | 1,301 | 1,317 | 1,288 | +1.23 | -2.20 | Violencia Familiar |
| Metropolitano | — | **La Guardia** (`BO-S`) | 6/9 | 1,198 | 1,113 | 1,063 | -7.10 | -4.49 | Violencia Familiar |
| Metropolitano | — | **Cotoca** (`BO-S`) | 6/9 | 798 | 854 | 853 | +7.02 | -0.12 | Violencia Familiar |
| Metropolitano | — | **Viacha** (`BO-L`) | 8/9 | 322 | 556 | 435 | **+72.67** | -21.76 | Violencia Familiar |
| Fronterizo | 11 | **Yacuiba** (`BO-T`) | **9/9** | 819 | 1,405 | 950 | **+71.55** | -32.38 | Propiedad |
| Fronterizo | — | **Bermejo** (`BO-T`) | **9/9** | 409 | 412 | 436 | +0.73 | +5.83 | Violencia Familiar |
| Fronterizo | — | **Guayaramerín** (`BO-B`) | 8/9 | 200 | 311 | 274 | **+55.50** | -11.90 | Propiedad |
| Fronterizo | — | **Puerto Quijarro** (`BO-S`) | 3/9 | 286 | 290 | 304 | +1.40 | +4.83 | Violencia Familiar |
| Fronterizo | — | **San Ignacio de Velasco** (`BO-S`) | 6/9 | 169 | 273 | 257 | **+61.54** | -5.86 | Propiedad |
| Fronterizo | — | **Villazón** (`BO-P`) | 6/9 | 304 | 244 | 211 | -19.74 | -13.52 | Violencia Familiar |
| Fronterizo | — | **Puerto Suárez** (`BO-S`) | 3/9 | 38 | 108 | 110 | **+184.21** | +1.85 | Propiedad |
| Fronterizo | — | **Copacabana** (`BO-L`) | 3/9 | 13 | 23 | 60 | +76.92 | **+160.87** | Personas |
| Productivo | 21 | **Montero** (`BO-S`) | 8/9 | 1,844 | 1,581 | 1,798 | -14.26 | +13.73 | Violencia Familiar |
| Productivo | — | **Yapacaní** (`BO-S`) | 8/9 | 974 | 769 | 690 | -21.05 | -10.27 | Violencia Familiar |
| Productivo | — | **Riberalta** (`BO-B`) | **9/9** | 970 | 723 | 1,021 | -25.46 | **+41.22** | Propiedad |
| Productivo | — | **Villamontes** (`BO-T`) | 5/9 | 390 | 289 | 268 | -25.90 | -7.27 | Violencia Familiar |
| Productivo | — | **Caranavi** (`BO-L`) | 2/9 | 128 | 215 | 184 | +67.97 | -14.42 | Violencia Familiar |
| Productivo | — | **Puerto Villarroel** (`BO-C`) | 5/9 | 159 | 210 | 273 | +32.08 | +30.00 | Violencia Familiar |
| Minero | 5 | **Llallagua** (`BO-P`) | 8/9 | 416 | 265 | 209 | -36.30 | -21.13 | Violencia Familiar |
| Minero | — | **Uncía** (`BO-P`) | 3/9 | 61 | 82 | 71 | +34.43 | -13.41 | Violencia Familiar |
| Minero | — | **Huanuni** (`BO-O`) | 6/9 | 114 | 48 | 58 | -57.89 | +20.83 | Propiedad |
| Intermedio/Rural | 45 | **Tupiza** (`BO-P`) / **Punata** (`BO-C`) / **Achacachi** (`BO-L`) | 8/6/4 | 499 / 273 / 66 | 352 / 277 / 209 | 264 / 300 / 196 | -29.5 / +1.5 / +216.7 | -25.0 / +8.3 / -6.2 | Violencia Familiar |

**Patrones territoriales clave fuera de las capitales:**

- **Coronas metropolitanas en expansión:** La conurbación **Santa Cruz (Warnes, La Guardia, Cotoca, El Torno)**, el área metropolitana **Kanata (Sacaba, Quillacollo, Tiquipaya, Colcapirhua, Sipe Sipe, Vinto)** y **Viacha** (anillo de El Alto–La Paz) absorben un flujo creciente de denuncias. En **Sacaba** (`+46.28%` en 2019–2024; `+7.02%` en 2025p) la Propiedad pasó de `282` (2019) a `359` (2024) y `433` (2025p, `13.78%` de `BO-C`); en **Warnes** la Propiedad subió a `607` (2024) y `678` (2025p), además de encabezar los avasallamientos en Santa Cruz (`6` en 2024; `14.63%` del depto). En **Viacha**, los avasallamientos subieron de `1` (2019) a `7` (2024) y `10` (2025p, `14.29%` de `BO-L`).
- **Fronteras como polos de delitos patrimoniales, armas y trata:** A diferencia de los municipios metropolitanos (donde predomina Violencia Familiar), en **Yacuiba** (frontera con Argentina; `566` delitos contra la propiedad en 2024 = `23.75%` de Tarija; `11` de armas = `44.00%`; `14` de trata = `15.38%`), **Guayaramerín** (frontera con Brasil) y **San Ignacio de Velasco** (Chiquitania-Brasil; `12` de armas en 2024 y `14` en 2025p = `15.91%` de `BO-S`), el principal motor es el delito contra la propiedad o las armas de fuego. En **Bermejo** (frontera con Argentina), en 2025(p) repuntaron armas (`1 → 7`, `36.84%` de `BO-T`), trata (`6 → 10`) y delitos contra la vida (`3 → 11`).
- **Hubs productivos y amazónicos:** **Montero** (Norte Integrado) y **Riberalta** (Amazonía norte) destacan en volumen total (`8/9` y `9/9` apartados respectivamente). **Riberalta** concentra en 2024–2025p el **25.58% → 36.70%** de los delitos contra la propiedad de Beni (`397 → 545`), **72.22% → 83.33%** de sus avasallamientos (`13 → 5`) y **32.35% → 39.29%** de trata. En el Trópico de Cochabamba, **Puerto Villarroel** (`+32.08%` en 2019–2024 y `+30.00%` YoY en 2025p) y **Villa Tunari** (`+41.48%` YoY en 2025p) muestran repunte reciente en 2025(p).
- **Municipios mineros:** **Llallagua** (`8/9`), **Uncía** (`3/9`) y **Huanuni** (`6/9`) exhiben trayectorias de reducción sustancial en 2019–2024 (`-36.30%` en Llallagua; `-57.89%` en Huanuni), salvo **Uncía** (`+34.43%` en 2019–2024, impulsada por violencia familiar y lesiones).

---

## 5. Desagregación municipal de la anomalía 2025(p) en *Delitos contra la vida*

Entre 2024 y 2025(p), las denuncias nacionales de `04_delitos_contra_la_vida` más que se duplicaron (**453 → 964**, **+511** casos, **+112.80%**), explicadas en **92.0%** por **Homicidio** (`269 → 739`, `+470` casos en `4.1.1.2`), mientras Asesinato (`75 → 108`), Infanticidio (`21 → 28`), Parricidio (`4 → 6`) y Feminicidio (`84 → 83`) variaron en magnitudes acotadas. El cruce de `4.1.1.3` con `4.2.*.1.1`, `4.2.*.1.2` y `4.2.*.1.3` muestra dónde y cómo se produjo el salto:

| Municipio | Depto | Tipo | 2024 | 2025p | Delta abs. | YoY (%) | Peso depto 2025p (%) | Patrón departamental en `4.2.*.1.2` y `4.2.*.1.3` |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **Santa Cruz de la Sierra** | `BO-S` | Capital | 34 | 262 | **+228** | **+670.59** | 60.23 | `BO-S` Homicidio `97 → 381`; meseta ene–ago (34–53/mes) y caída dic (`9`). |
| **Oruro** | `BO-O` | Capital | 21 | 120 | **+99** | **+471.43** | 93.75 | `BO-O` Homicidio `17 → 112`; pico mar–oct (8–19/mes) y caída nov–dic (`1, 0`). |
| **Cochabamba** | `BO-C` | Capital | 29 | 58 | **+29** | +100.00 | 35.15 | `BO-C` Homicidio `85 → 107`, Asesinato `20 → 39` (distribuidos todo el año). |
| **Riberalta** | `BO-B` | Productivo | 12 | 37 | **+25** | +208.33 | 56.92 | `BO-B` Homicidio `16 → 48` (concentrado mar–dic, sin caída final). |
| **Warnes** | `BO-S` | Metropolitano | 23 | 46 | **+23** | +100.00 | 10.57 | Segundo foco de `BO-S` tras la capital. |
| **Resto de municipios (`BO-S`)** | `BO-S` | Agregado | 28 | 43 | **+15** | +53.57 | 9.89 | Dispersión periférica en Santa Cruz. |
| **Trinidad** | `BO-B` | Capital | 2 | 16 | **+14** | +700.00 | 24.62 | Acompaña a Riberalta en el salto de Beni (`33 → 65`). |
| **Cobija** | `BO-N` | Capital | 11 | 24 | **+13** | +118.18 | 100.00 | `BO-N` Homicidio `7 → 22` (100% concentrado en Cobija). |
| **Yapacaní** | `BO-S` | Productivo | 3 | 13 | **+10** | +333.33 | 2.99 | Corredor Norte Integrado–Chapare. |
| **Chimoré** | `BO-C` | Productivo | 0 | 10 | **+10** | NA | 6.06 | Trópico de Cochabamba (`135 → 191` parcial total en Villa Tunari, `0 → 10` Chimoré). |
| **Sacaba / La Paz / Montero / Sucre / Bermejo** | Varios | Mixto | 56 | 96 | **+8** c/u | +40 a +267 | — | Incrementos moderados en ejes urbanos y Bermejo (`3 → 11`). |
| **Total 10 Ciudades (`4.1.1.3`)** | **BO** | **Capitales+EA** | **151** | **549** | **+398** | **+263.58** | **56.95 nac.** | **Concentra 77.9% del incremento nacional (`+398` de `+511`).** |

**Interpretación diagnóstica:**

- **Anomalía estadística preliminar en Santa Cruz de la Sierra y Oruro:** Solo estas dos capitales explican **+327** de los `+511` casos adicionales del país (**64.0%** del salto nacional). Su concentración en la subcategoría genérica *Homicidio* (no en Asesinato ni Feminicidio) y su perfil mensual en `4.2.7.1.3` (359 casos entre enero y agosto en Santa Cruz frente a `9` en diciembre) y `4.2.4.1.3` (115 casos entre marzo y octubre en Oruro frente a `1` en noviembre y `0` en diciembre) sugieren fuertemente un **sesgo temporal de registro o codificación preliminar** en 2025(p) (por ejemplo, carga provisional de muertes en investigación o hechos de tránsito/causas externas pendientes de tipificación definitiva), fenómeno que deberá validarse cuando se publiquen las cifras definitivas 2025.
- **Presiones localizadas fuera de ese patrón:** En **Riberalta** (`12 → 37`), **Warnes** (`23 → 46`), **Trinidad** (`2 → 16`), **Cobija** (`11 → 24`), **Chimoré** (`0 → 10`), **Yapacaní** (`3 → 13`), **Viacha** (`6 → 13`) y **Bermejo** (`3 → 11`), los aumentos aparecen distribuidos en corredores amazónicos, fronterizos, metropolitanos y del Trópico, ameritando monitoreo específico independiente de la anomalía de las dos grandes capitales.

---

## 6. Concentración espacial intradepartamental (CR1, CR3, Resto y HHI)

En [concentracion_espacial_municipal.csv](file:///workspace/obscd/reports/tables/concentracion_espacial_municipal.csv) se evalúan las métricas de concentración para los 9 departamentos × 9 apartados en `2019`, `2024` y `2025p`. Para evitar sesgos por la categoría residual `Resto de municipios`, se reportan simultáneamente:

- `hhi_nominales_base10000` $= \sum_{i \in \text{nom}} (100 \cdot x_i / \sum_{j \in \text{nom}} x_j)^2$: concentración pura entre los municipios nominalmente desagregados.
- `hhi_incluyendo_resto_cota_inf` $= \sum_{i \in \text{nom}} (100 \cdot x_i / T_{\text{depto}})^2$: **cota inferior exacta** del HHI departamental real (asumiendo atomización máxima dentro de `Resto`).
- `hhi_incluyendo_resto_cota_sup` $= \text{HHI}_{\text{inf}} + (100 \cdot x_{\text{resto}} / T_{\text{depto}})^2$: **cota superior** (tratando `Resto` como una sola entidad).

### 6.1 Perfil estructural por departamento (promedio 2024 de los 9 apartados)

| Departamento | `CR1` medio (%) | Rango `CR1` (%) | `HHI_inf` medio | `% Resto` medio (%) | Régimen territorial predominante |
| :--- | ---: | ---: | ---: | ---: | :--- |
| **Pando (`BO-N`)** | 96.6 | 85.6 – 100.0 | 9,365.7 | 1.3 | **Monocéntrico extremo** en Cobija (`HHI_inf = 10,000` en 4 apartados; `9,908.6` en Propiedad). |
| **Chuquisaca (`BO-H`)** | 82.6 | 50.0 – 100.0 | 7,225.0 | 10.3 | **Monocéntrico alto** en Sucre (90.2% en VF, 96.9% implícito en Propiedad); dispersión en Vida (`CR1 = 50%`, `Resto = 50%`). |
| **Oruro (`BO-O`)** | 80.5 | 33.3 – 100.0 | 7,183.3 | 4.5 | **Monocéntrico alto** en Oruro (91.2% en VF, 85.6% en Propiedad), con focos mineros/corredor en Huanuni y Challapata. |
| **Tarija (`BO-T`)** | 53.0 | 39.9 – 69.9 | 3,822.3 | 7.3 | **Tripolar** Tarija–Yacuiba–Bermejo (`CR3 = 74%–94%`; Yacuiba alcanza 44% de armas y 23.8% de propiedad en 2024). |
| **Potosí (`BO-P`)** | 53.2 | 29.2 – 70.8 | 3,433.4 | 20.9 | **Policéntrico disperso** Potosí–Tupiza–Llallagua–Villazón, con alto `% Resto` en Armas (45.5%), Vida (40.0%) y Trata (33.3%). |
| **Santa Cruz (`BO-S`)** | 50.0 | 9.8 – 81.0 | 3,203.7 | 16.4 | **Metropolitano–productivo**: alta concentración en Trata (`81.0%`), pero dispersión extrema en Avasallamientos (`CR1 = 9.8%`, `Resto = 31.7%`, `HHI_inf = 761.5`) y Vida 2024 (`CR1 = 25.0%` → sube a `60.2%` en 2025p por la anomalía). |
| **Cochabamba (`BO-C`)** | 50.0 | 22.8 – 66.3 | 2,943.7 | 17.9 | **Metropolitano–Trópico**: corona Kanata (`CR3 = 74.3%` en VF, `81.2%` en Propiedad) + foco de Vida/Armas en el Trópico y `% Resto` elevado (35.7% en Armas, 27.3% en Avasallamientos). |
| **La Paz (`BO-L`)** | 43.5 | 23.6 – 66.7 | 3,748.9 | 10.1 | **Bicéfalo (`La Paz + El Alto`)**: `CR1` moderado, pero `CR1+El Alto` alcanza **84.6%** en VF, **88.5%** en Personas (`El Alto` supera a `La Paz` con `2,120` vs `769`), **94.5%** en Propiedad y **96.3%** en Trata. |
| **Beni (`BO-B`)** | 42.0 | 6.1 – 63.0 | 3,540.4 | 5.8 | **Bipolar–amazónico** Trinidad–Riberalta–Guayaramerín: en 2024 Riberalta supera ampliamente a Trinidad en Vida (`CR1 = 6.1%`) y Avasallamientos (`13` vs `3`, `72.2%` del depto). |

- **Dinámica de `HHI` y `Resto` 2019→2024→2025p:** Los delitos de **Trata y tráfico** (`BO-S` `HHI_inf = 6,593.4`, `BO-L` `4,763.3`, `BO-C` `4,477.0`) y **Propiedad** (`BO-N` `9,908.6`, `BO-O` `7,383.1`, `BO-T` `5,250.8`, `BO-P` `5,239.7`, `BO-L` `5,230.2`) exhiben los niveles de concentración urbana más elevados, reflejando tanto concentración demográfica/comercial como mayor capacidad de denuncia en sedes capitales. En contraste, **Armas de fuego**, **Avasallamientos** y **Delitos contra la vida** (antes de la anomalía 2025) muestran los mayores porcentajes en `Resto de municipios` (20%–50%), revelando vulnerabilidades rurales, fronterizas y de tierras bajas insuficientemente desagregadas.

---

## 7. Limitaciones metodológicas y recomendaciones de uso

1. **Sesgo de truncamiento en `Resto de municipios`:** Los cuadros `*.2.<depto>.1.1` solo nominan los municipios de mayor incidencia en cada delito. Un mismo municipio puede aparecer en `8/9` apartados y quedar subsumido en `Resto` en el noveno (ej. `Warnes` o `Sacaba` fuera de `Trata` o `Armas`), mientras que la gran mayoría de los ~340 municipios del país nunca aparece nominalmente. Por ello, `metricas_municipales_completas.csv` y `resumen_municipios_cobertura.csv` nunca imputan `0` a apartados ausentes ni mezclan `Resto de municipios` en rankings nominales.
2. **Vacío fuente de Chuquisaca (`BO-H`) en Apartado 09:** Al no existir `9.2.1.1.1` en el E-Dossier, solo Sucre cuenta con serie exacta de delitos contra la propiedad (incorporada desde `9.1.1.3`). Para los 12 municipios no capitales de Chuquisaca y `BO-H:RESTO_DE_MUNICIPIOS`, la celda queda marcada explícitamente como `NA` con `flag_bo_h_propiedad_na = True`. El residual `9.1.1.1 - 9.1.1.3` muestra que fuera de Sucre hubo apenas entre `3` (2019) y `56` (2025p) denuncias departamentales de propiedad.
3. **Ausencia de denominadores poblacionales oficiales para municipios no capitales:** El Apartado 13 solo publica tasas por 100,000 hab. y densidades por 100 km² para las 9 capitales y El Alto. Para calcular tasas municipales en Warnes, Sacaba, Yacuiba, Montero, Riberalta u otros municipios intermedios, se requerirá cruzar las claves `categoria_concepto_id` / `categoria_codigo_estandar` con los resultados oficiales definitivos por municipio del **Censo 2024 (INE)**.
4. **Cifra negra y "paradoja de la denuncia":** Como toda estadística de registros policiales administrativos, los incrementos de denuncias en ciudades con expansión de servicios FELCV/FELCC (ej. La Paz, El Alto, Cochabamba, Sacaba, Viacha o Achacachi en violencia familiar) pueden reflejar mayor acceso o propensión a denunciar además de cambios en la incidencia real; inversamente, los bajos registros en municipios rurales o en El Alto para delitos contra la propiedad (`81.45/100k` vs. `651.03/100k` en Tarija) pueden obedecer a subregistro o menor denuncia formal.
5. **Carácter preliminar de `2025(p)`:** Tanto la brecha `*_0.xlsx` (`33` casos en 10 ciudades; `64` nacional) como la meseta anómala de homicidios en Santa Cruz de la Sierra y Oruro exigen mantener la ventana **2019–2024** como línea base definitiva en evaluaciones de política pública hasta que el OBSCD publique la consolidación definitiva de la gestión 2025.
